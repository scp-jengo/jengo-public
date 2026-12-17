using JengoStarter.Api.Models;
using Microsoft.EntityFrameworkCore;

namespace JengoStarter.Api.Data;

public class AppDbContext(DbContextOptions<AppDbContext> options) : DbContext(options)
{
    public DbSet<User> Users => Set<User>();
}
