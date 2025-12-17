#!/bin/bash
# Deployment script for GitHub Pages

# Check if build folder exists
if [ ! -d "build" ]; then
  echo "Build folder does not exist. Please run 'npm run build' first."
  exit 1
fi

# Save the current branch
current_branch=$(git branch --show-current)

# Create a temporary directory
temp_dir=$(mktemp -d)

# Copy the build folder to the temporary directory
cp -r build/* "$temp_dir/"

# Checkout the gh-pages branch (create if it doesn't exist)
if git rev-parse --verify gh-pages >/dev/null 2>&1; then
  git checkout gh-pages
  # Clear the current content
  git rm -rf .
else
  git checkout --orphan gh-pages
fi

# Copy the built site to the current directory
cp -r "$temp_dir"/* .

# Add all files
git add .

# Commit the changes
git config user.name "salmano7"
git config user.email "msalman221020@gmail.com"
git commit -m "Deploy website - $(date)"

# Push to GitHub Pages
git push origin gh-pages

# Switch back to the original branch
git checkout "$current_branch"

echo "Deployment completed successfully!"