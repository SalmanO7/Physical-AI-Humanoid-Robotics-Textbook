# PowerShell Deployment script for GitHub Pages

# Check if build folder exists
if (-not (Test-Path "build")) {
    Write-Host "Build folder does not exist. Please run 'npm run build' first." -ForegroundColor Red
    exit 1
}

# Save the current branch
$currentBranch = git branch --show-current
Write-Host "Current branch: $currentBranch" -ForegroundColor Green

# Create a temporary directory
$tempDir = New-TemporaryFile
Remove-Item $tempDir  # Remove the temporary file to create a directory
New-Item -ItemType Directory -Path $tempDir | Out-Null

# Copy the build folder contents to the temporary directory
Copy-Item -Path "build\*" -Destination $tempDir -Recurse

# Checkout the gh-pages branch (create if it doesn't exist)
$ghPagesExists = git branch --list | Select-String -Pattern "gh-pages"
if ($ghPagesExists) {
    git checkout gh-pages
    # Clear the current content
    Remove-Item .\* -Recurse -Force
} else {
    git checkout --orphan gh-pages
}

# Copy the built site to the current directory
Copy-Item -Path "$tempDir\*" -Destination . -Recurse

# Add all files
git add .

# Commit the changes
git config user.name "salmano7"
git config user.email "msalman221020@gmail.com"
$commitMessage = "Deploy website - $(Get-Date -Format 'yyyy-MM-dd HH:mm:ss')"
git commit -m $commitMessage

# Push to GitHub Pages
git push origin gh-pages

# Switch back to the original branch
git checkout $currentBranch

Write-Host "Deployment completed successfully!" -ForegroundColor Green