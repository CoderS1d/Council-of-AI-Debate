# 📷 Screenshot Setup Instructions

To complete your GitHub-ready README, save your screenshots with these exact names:

## Required Screenshot Names

Save the images you provided in the `docs/screenshots/` folder with these names:

1. **Main Interface Screenshot**  
   Save as: `council-of-ai\docs\screenshots\Screenshot 2026-02-26 190622.png`  
   (The first image showing the Council of AI header, settings sidebar, Ask the Council section, and Debate Log)

2. **Agent Responses Screenshot**  
   Save as: `council-of-ai\docs\screenshots\Screenshot 2026-02-26 190700.png`  
   (Shows Skeptic, Analyst, Empath, Coach responses with predicted preference order)

3. **Judge's Final Answer Screenshot**  
   Save as: `council-of-ai\docs\screenshots\Screenshot 2026-02-26 190717.png`  
   (Shows the purple gradient card with Judge's synthesis, Next Actions, and Key Risks)

4. **Generate Artifact Screenshot**  
   Save as: `council-of-ai\docs\screenshots\Screenshot 2026-02-26 190729.png`  
   (Shows the artifact generator with Action Checklist dropdown and generated checklist)

5. **Save Feedback Screenshot**  
   Save as: `council-of-ai\docs\screenshots\Screenshot 2026-02-26 190744.png`  
   (Shows rating sliders for each agent and radio buttons for best response selection)

## Quick Commands

### Windows (PowerShell)
```powershell
# The directory is already created
# Just copy your images there with the correct names
Copy-Item "path\to\your\image1.png" "docs\screenshots\01-main-interface.png"
Copy-Item "path\to\your\image2.png" "docs\screenshots\02-agent-responses.png"
Copy-Item "path\to\your\image3.png" "docs\screenshots\03-judge-final.png"
Copy-Item "path\to\your\image4.png" "docs\screenshots\04-artifact-generator.png"
Copy-Item "path\to\your\image5.png" "docs\screenshots\05-feedback-section.png"
```

### Linux/Mac
```bash
# The directory is already created
# Just copy your images there with the correct names
cp /path/to/your/image1.png docs/screenshots/01-main-interface.png
cp /path/to/your/image2.png docs/screenshots/02-agent-responses.png
cp /path/to/your/image3.png docs/screenshots/03-judge-final.png
cp /path/to/your/image4.png docs/screenshots/04-artifact-generator.png
cp /path/to/your/image5.png docs/screenshots/05-feedback-section.png
```

## Alternative: Manual Copy

1. Open the `docs/screenshots/` folder in your file explorer
2. Copy the 5 images you have
3. Rename them according to the list above

## Verify Setup

After copying the images, verify they're in place:

```bash
# Windows
dir docs\screenshots\

# Linux/Mac
ls -la docs/screenshots/
```

You should see:
```
01-main-interface.png
02-agent-responses.png
03-judge-final.png
04-artifact-generator.png
05-feedback-section.png
```

## Push to GitHub

Once screenshots are in place:

```bash
# Add all files
git add .

# Commit with descriptive message
git commit -m "Add comprehensive README with screenshots and documentation"

# Push to GitHub
git push origin main
```

Your README will now display beautifully on GitHub with all screenshots embedded! 🎉

---

## Tips

- **Image Size**: Keep images under 1MB each for faster loading
- **Format**: PNG is preferred for UI screenshots (better quality than JPG)
- **Resolution**: 1920x1080 or higher looks best on GitHub
- **Alt Text**: Already added in README for accessibility

## Need Help?

If you encounter any issues:
1. Check that the `docs/screenshots/` folder exists
2. Verify image file extensions are `.png` (lowercase)
3. Ensure no spaces in filenames
4. Check file permissions (should be readable)

Once complete, your README will be fully GitHub-ready! 🚀
