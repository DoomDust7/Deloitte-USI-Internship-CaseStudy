using Microsoft.AspNetCore.Mvc;
using Microsoft.EntityFrameworkCore;
using NikeAnalytics.Data;
using NikeAnalytics.Models;

namespace NikeAnalytics.Controllers;

public class UserController(ApplicationDbContext db) : Controller
{
    [HttpGet]
    public async Task<IActionResult> Manage()
    {
        var userId = HttpContext.Session.GetInt32("UserId");
        if (userId is null) return RedirectToAction("Login", "Account");

        var user = await db.Users.FindAsync(userId.Value);
        if (user is null) return RedirectToAction("Login", "Account");

        return View(new UserManageViewModel
        {
            FirstName = user.FirstName,
            LastName = user.LastName,
            Email = user.Email,
            MobileNumber = user.MobileNumber
        });
    }

    [HttpPost]
    public async Task<IActionResult> Manage(UserManageViewModel model)
    {
        var userId = HttpContext.Session.GetInt32("UserId");
        if (userId is null) return RedirectToAction("Login", "Account");

        if (!ModelState.IsValid) return View(model);

        var user = await db.Users.FindAsync(userId.Value);
        if (user is null) return RedirectToAction("Login", "Account");

        if (!BCrypt.Net.BCrypt.Verify(model.CurrentPassword, user.PasswordHash))
        {
            ModelState.AddModelError("CurrentPassword", "Current password is incorrect.");
            return View(model);
        }

        if (model.Email != user.Email && await db.Users.AnyAsync(u => u.Email == model.Email && u.Id != user.Id))
        {
            ModelState.AddModelError("Email", "This email is already in use.");
            return View(model);
        }

        user.FirstName = model.FirstName;
        user.LastName = model.LastName;
        user.Email = model.Email;
        user.MobileNumber = model.MobileNumber;

        if (!string.IsNullOrWhiteSpace(model.NewPassword))
            user.PasswordHash = BCrypt.Net.BCrypt.HashPassword(model.NewPassword);

        await db.SaveChangesAsync();
        HttpContext.Session.SetString("UserName", $"{user.FirstName} {user.LastName}");

        TempData["Success"] = "Profile updated successfully.";
        return RedirectToAction("Manage");
    }
}
