using System.Security.Claims;
using System.Text.Json;
using JengoStarter.Api.Data;
using JengoStarter.Api.Models;
using Microsoft.AspNetCore.Authentication;
using Microsoft.AspNetCore.Authentication.Cookies;
using Microsoft.AspNetCore.Authentication.OpenIdConnect;
using Microsoft.EntityFrameworkCore;
using Microsoft.IdentityModel.Protocols.OpenIdConnect;

var builder = WebApplication.CreateBuilder(args);

// Machine-local overrides — secrets and per-machine settings (gitignored).
builder.Configuration.AddJsonFile("appsettings.Local.json", optional: true, reloadOnChange: true);

builder.Services.AddControllers();

builder.Services.AddDbContext<AppDbContext>(options =>
    options.UseSqlite(builder.Configuration.GetConnectionString("Default")
        ?? $"Data Source={Path.Combine(AppContext.BaseDirectory, "jengostarter.db")}"));

// ── IAM / OIDC Authentication ─────────────────────────────────────────────────
// Dev bypass: Auth:DevUser in appsettings.Development.json signs in automatically —
// only honored in the Development environment, so it can never leak into production.
var devUser = builder.Environment.IsDevelopment() ? builder.Configuration["Auth:DevUser"] : null;

builder.Services.AddAuthentication(options =>
{
    options.DefaultScheme = CookieAuthenticationDefaults.AuthenticationScheme;
    options.DefaultChallengeScheme = devUser == null
        ? OpenIdConnectDefaults.AuthenticationScheme
        : CookieAuthenticationDefaults.AuthenticationScheme;
})
.AddCookie(CookieAuthenticationDefaults.AuthenticationScheme, options =>
{
    options.Cookie.Name = "jengostarter_session";
    options.Cookie.HttpOnly = true;
    options.Cookie.SameSite = SameSiteMode.Lax;
    options.ExpireTimeSpan = TimeSpan.FromHours(8);
    options.Events.OnRedirectToLogin = ctx =>
    {
        // API calls get a 401, not a redirect — the SPA handles login itself.
        if (ctx.Request.Path.StartsWithSegments("/api"))
        {
            ctx.Response.StatusCode = StatusCodes.Status401Unauthorized;
            return Task.CompletedTask;
        }
        ctx.Response.Redirect(ctx.RedirectUri);
        return Task.CompletedTask;
    };
    options.Events.OnRedirectToAccessDenied = ctx =>
    {
        if (ctx.Request.Path.StartsWithSegments("/api"))
        {
            ctx.Response.StatusCode = StatusCodes.Status403Forbidden;
            return Task.CompletedTask;
        }
        ctx.Response.Redirect(ctx.RedirectUri);
        return Task.CompletedTask;
    };

    if (devUser != null)
    {
        // Auto-sign-in for local dev without a running IAM instance.
        options.Events.OnValidatePrincipal = async ctx =>
        {
            if (!ctx.Principal!.Identity!.IsAuthenticated)
            {
                var claims = new[]
                {
                    new Claim(ClaimTypes.NameIdentifier, "dev-user"),
                    new Claim(ClaimTypes.Name, devUser),
                    new Claim(ClaimTypes.Email, "dev@localhost"),
                    new Claim("role", "admin"),
                };
                var identity = new ClaimsIdentity(claims, CookieAuthenticationDefaults.AuthenticationScheme,
                    ClaimTypes.Name, ClaimTypes.Role);
                ctx.ReplacePrincipal(new ClaimsPrincipal(identity));
            }
            await Task.CompletedTask;
        };
    }
})
.AddOpenIdConnect(OpenIdConnectDefaults.AuthenticationScheme, options =>
{
    // Authority may carry a path prefix (e.g. /auth). Claims are read from the id_token
    // (not the userinfo endpoint), which keeps the flow independent of userinfo support.
    options.Authority = builder.Configuration["Auth:Authority"] ?? "https://iam.example.com/auth";
    options.ClientId = builder.Configuration["Auth:ClientId"] ?? "jengostarter";
    options.ClientSecret = builder.Configuration["Auth:ClientSecret"] ?? "";
    options.ResponseType = OpenIdConnectResponseType.Code;
    options.UsePkce = true;
    options.SaveTokens = false;
    options.GetClaimsFromUserInfoEndpoint = false;
    options.CallbackPath = "/signin-oidc";
    options.SignedOutCallbackPath = "/signout-oidc";
    options.Scope.Clear();
    options.Scope.Add("openid");
    options.Scope.Add("profile");
    options.Scope.Add("email");
    options.RequireHttpsMetadata = !builder.Environment.IsDevelopment();
    options.TokenValidationParameters.NameClaimType = "name";
    options.TokenValidationParameters.RoleClaimType = "role";
    options.CorrelationCookie.SecurePolicy = CookieSecurePolicy.SameAsRequest;
    options.NonceCookie.SecurePolicy = CookieSecurePolicy.SameAsRequest;

    // On successful sign-in: upsert the user in the local DB and stamp last login.
    options.Events.OnTicketReceived = async ctx =>
    {
        var db = ctx.HttpContext.RequestServices.GetRequiredService<AppDbContext>();
        var principal = ctx.Principal!;
        var subject = principal.FindFirstValue(ClaimTypes.NameIdentifier) ?? "";
        var name = principal.FindFirstValue(ClaimTypes.Name) ?? "";
        var email = principal.FindFirstValue(ClaimTypes.Email) ?? "";
        var roles = principal.FindAll(ClaimTypes.Role).Select(c => c.Value).ToList();

        var user = await db.Users.FirstOrDefaultAsync(u => u.Subject == subject, ctx.HttpContext.RequestAborted);
        if (user == null)
        {
            user = new User { Subject = subject };
            db.Users.Add(user);
        }
        user.Name = name;
        user.Email = email;
        user.IamRolesJson = JsonSerializer.Serialize(roles);
        user.LastLoginUtc = DateTime.UtcNow;
        await db.SaveChangesAsync(ctx.HttpContext.RequestAborted);
    };
});

builder.Services.AddAuthorization();

var app = builder.Build();

// Ensure database exists.
using (var scope = app.Services.CreateScope())
{
    var db = scope.ServiceProvider.GetRequiredService<AppDbContext>();
    db.Database.EnsureCreated();

    // Dev auto-sign-in: ensure the dev user row exists so /api/auth/me returns something.
    if (devUser != null && !db.Users.Any(u => u.Subject == "dev-user"))
    {
        db.Users.Add(new User
        {
            Subject = "dev-user",
            Name = devUser,
            Email = "dev@localhost",
            IamRolesJson = "[\"admin\"]",
        });
        db.SaveChanges();
    }
}

// Automatically sign in the dev user on every request if the bypass is active.
if (devUser != null)
{
    app.Use(async (ctx, next) =>
    {
        if (!ctx.User.Identity!.IsAuthenticated && !ctx.Request.Path.StartsWithSegments("/signin-oidc"))
        {
            var claims = new[]
            {
                new Claim(ClaimTypes.NameIdentifier, "dev-user"),
                new Claim(ClaimTypes.Name, devUser),
                new Claim(ClaimTypes.Email, "dev@localhost"),
                new Claim("role", "admin"),
            };
            var identity = new ClaimsIdentity(claims, CookieAuthenticationDefaults.AuthenticationScheme,
                ClaimTypes.Name, ClaimTypes.Role);
            ctx.User = new ClaimsPrincipal(identity);
        }
        await next();
    });
}

app.UseAuthentication();
app.UseAuthorization();

app.MapControllers();

// Serve Vite build from wwwroot; fall back to index.html for SPA deep-links.
app.UseStaticFiles();
app.MapFallbackToFile("index.html");

app.Run();
