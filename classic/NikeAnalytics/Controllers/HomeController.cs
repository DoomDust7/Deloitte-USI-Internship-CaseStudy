using Microsoft.AspNetCore.Mvc;
using Microsoft.EntityFrameworkCore;
using NikeAnalytics.Data;

namespace NikeAnalytics.Controllers;

public class HomeController(ApplicationDbContext db) : Controller
{
    public async Task<IActionResult> Index()
    {
        var userId = HttpContext.Session.GetInt32("UserId");
        if (userId is null) return RedirectToAction("Login", "Account");

        var files = await db.UploadedFiles
            .Include(f => f.User)
            .Where(f => f.UserId == userId)
            .OrderByDescending(f => f.CreatedOn)
            .ToListAsync();

        return View(files);
    }
}
