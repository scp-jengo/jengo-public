using System.Security.Claims;
using System.Text.Json;
using JengoStarter.Api.Data;
using Microsoft.AspNetCore.Authentication;
using Microsoft.AspNetCore.Authentication.Cookies;
using Microsoft.AspNetCore.Authentication.OpenIdConnect;
using Microsoft.AspNetCore.Authorization;
using Microsoft.AspNetCore.Mvc;
using Microsoft.EntityFrameworkCore;

namespace JengoStarter.Api.Controllers;

[ApiController]
public class AuthController(AppDbContext db) : ControllerBase
{
    /// <summary>
    /// Returns the signed-in user's profile. The SPA polls this on load to decide
    /// whether to show login or the app shell. Returns 401 when not signed in.
    /// </summary>
    [HttpGet("/api/auth/me")]
    [Authorize]
    public async Task<IActionResult> Me()
    {
        var subject = User.FindFirstValue(ClaimTypes.NameIdentifier) ?? "";
        var user = await db.Users.FirstOrDefaultAsync(u => u.Subject == subject);
        if (user == null) return Unauthorized();

        var roles = JsonSerializer.Deserialize<string[]>(user.IamRolesJson) ?? [];

        return Ok(new
        {
            userId = user.Id,
            name = user.Name,
            email = user.Email,
            iamRoles = roles,
        });
    }

    /// <summary>
    /// Initiates the OIDC login flow. The browser is redirected to the IAM
    /// provider; after sign-in it returns to /signin-oidc which completes the
    /// challenge and sets the session cookie.
    /// </summary>
    [HttpGet("/api/auth/login")]
    public IActionResult Login([FromQuery] string? returnUrl)
    {
        // Only local relative URLs are allowed: anything else (absolute or protocol-relative) falls back to "/".
        var redirect = !string.IsNullOrEmpty(returnUrl) && Url.IsLocalUrl(returnUrl) ? returnUrl : "/";
        return Challenge(
            new AuthenticationProperties { RedirectUri = redirect },
            OpenIdConnectDefaults.AuthenticationScheme);
    }

    /// <summary>
    /// Clears the local session cookie and signs the user out of the IAM provider.
    /// </summary>
    [HttpPost("/api/auth/logout")]
    [Authorize]
    public IActionResult Logout()
    {
        return SignOut(
            new AuthenticationProperties { RedirectUri = "/" },
            CookieAuthenticationDefaults.AuthenticationScheme,
            OpenIdConnectDefaults.AuthenticationScheme);
    }
}
