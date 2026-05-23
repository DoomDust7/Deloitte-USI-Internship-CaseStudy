using Microsoft.AspNetCore.Mvc;
using Microsoft.EntityFrameworkCore;
using NikeAnalytics.Data;
using NikeAnalytics.Models;

namespace NikeAnalytics.Controllers;

public class AccountController(ApplicationDbContext db) : Controller
{
    [HttpGet]
    public IActionResult Login() => View();

    [HttpPost]
    public async Task<IActionResult> Login(LoginViewModel model)
    {
        if (!ModelState.IsValid) return View(model);

        var user = await db.Users.FirstOrDefaultAsync(u => u.Email == model.Email);
        if (user is null || !BCrypt.Net.BCrypt.Verify(model.Password, user.PasswordHash))
        {
            ModelState.AddModelError(string.Empty, "Invalid email or password.");
            return View(model);
        }

        HttpContext.Session.SetInt32("UserId", user.Id);
        HttpContext.Session.SetString("UserName", $"{user.FirstName} {user.LastName}");
        return RedirectToAction("Index", "Home");
    }

    [HttpGet]
    public IActionResult Signup() => View();

    [HttpPost]
    public async Task<IActionResult> Signup(SignupViewModel model)
    {
        if (!ModelState.IsValid) return View(model);

        if (await db.Users.AnyAsync(u => u.Email == model.Email))
        {
            ModelState.AddModelError("Email", "An account with this email already exists.");
            return View(model);
        }

        var user = new ApplicationUser
        {
            FirstName = model.FirstName,
            LastName = model.LastName,
            Email = model.Email,
            MobileNumber = model.MobileNumber,
            PasswordHash = BCrypt.Net.BCrypt.HashPassword(model.Password)
        };

        db.Users.Add(user);
        await db.SaveChangesAsync();

        HttpContext.Session.SetInt32("UserId", user.Id);
        HttpContext.Session.SetString("UserName", $"{user.FirstName} {user.LastName}");
        return RedirectToAction("Index", "Home");
    }

    public IActionResult Logout()
    {
        HttpContext.Session.Clear();
        return RedirectToAction("Login");
    }
}
