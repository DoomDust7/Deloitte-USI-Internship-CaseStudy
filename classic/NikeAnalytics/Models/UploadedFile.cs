namespace NikeAnalytics.Models;

public class UploadedFile
{
    public int Id { get; set; }
    public string FileName { get; set; } = string.Empty;
    public string FilePath { get; set; } = string.Empty;
    public DateTime CreatedOn { get; set; } = DateTime.UtcNow;
    public int UserId { get; set; }
    public ApplicationUser User { get; set; } = null!;
}
