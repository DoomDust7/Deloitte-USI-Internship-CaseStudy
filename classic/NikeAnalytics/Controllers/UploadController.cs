using Microsoft.AspNetCore.Mvc;
using NikeAnalytics.Data;
using NikeAnalytics.Models;

namespace NikeAnalytics.Controllers;

public class UploadController(ApplicationDbContext db, IWebHostEnvironment env) : Controller
{
    [HttpGet]
    public IActionResult Index()
    {
        var userId = HttpContext.Session.GetInt32("UserId");
        if (userId is null) return RedirectToAction("Login", "Account");
        return View();
    }

    [HttpPost]
    public async Task<IActionResult> Index(IFormFile file)
    {
        var userId = HttpContext.Session.GetInt32("UserId");
        if (userId is null) return RedirectToAction("Login", "Account");

        if (file is null || file.Length == 0)
        {
            ModelState.AddModelError(string.Empty, "Please select a file to upload.");
            return View();
        }

        var uploadsDir = Path.Combine(env.WebRootPath, "uploads");
        Directory.CreateDirectory(uploadsDir);

        var uniqueName = $"{Guid.NewGuid()}_{Path.GetFileName(file.FileName)}";
        var filePath = Path.Combine(uploadsDir, uniqueName);

        using (var stream = new FileStream(filePath, FileMode.Create))
            await file.CopyToAsync(stream);

        db.UploadedFiles.Add(new UploadedFile
        {
            FileName = file.FileName,
            FilePath = $"/uploads/{uniqueName}",
            UserId = userId.Value,
            CreatedOn = DateTime.UtcNow
        });
        await db.SaveChangesAsync();

        TempData["Success"] = $"'{file.FileName}' uploaded successfully!";
        return RedirectToAction("Index");
    }
}
