# ArcheoVis - Running the Updated UI

## Quick Start

### Prerequisites
- Node.js (v16+)
- npm or yarn
- Python 3.8+ (for backend)

### Running the Project

#### Option 1: Using the provided batch file
```bash
cd c:\Users\DhanyaSri\Downloads\ArcheoVis\ArcheoVis
run_project.bat
```

#### Option 2: Manual setup

**Backend:**
```bash
cd backend
pip install -r requirements.txt
python app.py
```

Backend will run on `http://localhost:5000`

**Frontend:**
```bash
cd frontend
npm install
npm run dev
```

Frontend will run on `http://localhost:5173` (Vite default)

## What's New in the UI

### Visual Changes
1. **Modern Dark Theme** - Deep navy backgrounds with sophisticated color accents
2. **Glassmorphism Design** - Frosted glass effect panels with blur
3. **Gradient Elements** - Logo text, buttons, and accents use gradients
4. **Enhanced Buttons** - Gold primary buttons with shadows and hover effects
5. **Better Typography** - Improved font rendering and spacing
6. **Smooth Animations** - Transitions and hover effects throughout

### Component Updates

#### 1. Header
- **Icon-based file upload** with dashed border
- **Status indicator** showing when image is loaded
- Better visual hierarchy

#### 2. Sidebar
- **Gradient brand name** (ArcheoVis)
- **Section separators** for better organization
- **Enhanced tool buttons** with active state
- **Reference width input** with unit display
- **Loading indicator** on action button

#### 3. Canvas
- **Dual-panel layout** side by side
- **View toggle buttons** for switching between visual and depth map
- **Floating metrics panel** with custom scrollbar
- **New sculpture metrics** such as relief sharpness, age estimation and real‑world dimensions appear automatically when analyzing sculptures
- **Empty state animation** with floating emoji
- **Better spacing and sizing**

## Testing the UI

### Test Cases

1. **Upload Test**
   - Click "📁 Upload Image" button
   - Select an image file
   - Verify "✓ Image loaded" indicator appears

2. **Mode Selection**
   - Click each tool button (Stone Inscriptions, Sculptures, etc.)
   - Verify button changes color to gold
   - Check that selection persists

3. **Reference Width**
   - Change the reference width value
   - Verify input accepts numbers
   - Test focus state (gold border should appear)

4. **Analysis Button**
   - Upload an image
   - Click "▶ Run Analysis" button
   - Button text should change to "⏳ Analyzing..."
   - Wait for backend response

5. **Results Display**
   - Verify both "Original" and "Analysis Result" panels display
   - Check "Visual" and "Depth Map" toggle (if depth map available)
   - Verify metrics overlay displays correctly
   - Test metrics panel scrolling

6. **Responsive Design**
   - Resize browser to test tablet view (768px)
   - Check that sidebar adapts to horizontal layout
   - Test mobile view (<768px)

7. **Interactive Effects**
   - Hover over buttons - should show visual feedback
   - Hover over file input - background should change
   - Focus on input fields - should show gold border
   - Scroll metrics panel - should show custom scrollbar

## Browser Compatibility

### Supported Browsers
- Chrome/Chromium 80+
- Firefox 78+
- Safari 13+
- Edge 80+

### Features Requiring Modern CSS
- CSS Variables
- CSS Grid & Flexbox
- Backdrop Filter (glassmorphism)
- Gradient Text
- CSS Animations

## Performance Notes

- UI renders smoothly with 60fps animations
- No heavy JavaScript, mostly CSS-based
- Lightweight component structure
- Optimized for quick page loads

## Customization

### Changing Colors
Edit the CSS variables in `frontend/src/index.css`:

```css
:root {
  --bg-dark: #0a0e27;      /* Main background */
  --accent-gold: #fbbf24;  /* Primary accent */
  --accent-blue: #38bdf8;  /* Secondary accent */
  /* etc... */
}
```

### Modifying Layouts
- Sidebar width: Edit `.sidebar { width: 280px; }`
- Panel spacing: Edit gap and padding values
- Button sizes: Modify padding in button classes

### Adjusting Animations
- Animation speed: Change `0.3s` values in transitions
- Hover effects: Modify transform and box-shadow values
- Empty state: Edit `float` keyframe animation

## Troubleshooting

### UI Not Loading
- Clear browser cache (Ctrl+Shift+Delete)
- Ensure Vite dev server is running (`npm run dev`)
- Check console for CSS errors (F12 → Console)

### Styling Issues
- Verify all CSS files are imported correctly
- Check that CSS variables are supported in your browser
- Ensure no conflicting CSS from extensions

### Layout Problems
- Check browser zoom level (should be 100%)
- Verify window is not too small (<400px width)
- Test in different browsers

### Performance Issues
- Disable browser extensions that inject CSS
- Clear browser cache
- Check network tab for slow asset loading

## Support

For issues or improvements, check the UI_UPDATES.md file for detailed change documentation.

---

**UI Version:** 2.0 (Modern Redesign)
**Last Updated:** January 30, 2026
**Status:** Production Ready ✓
