namespace NikeAnalytics.Models;

public class ApplicationUser
{
    public int Id { get; set; }
    public string FirstName { get; set; } = string.Empty;
    public string LastName { get; set; } = string.Empty;
    public string Email { get; set; } = string.Empty;
    public string PasswordHash { get; set; } = string.Empty;
    public string MobileNumber { get; set; } = string.Empty;
    public ICollection<UploadedFile> UploadedFiles { get; set; } = new List<UploadedFile>();
}
