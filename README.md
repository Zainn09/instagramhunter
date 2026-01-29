
Project Overview

This project was undertaken to demonstrate the team’s ability to solve real-time problems efficiently and securely. The focus was on delivering solutions that are not only functional but also safe, fast, and reliable, showcasing the team’s technical skills and innovative problem-solving abilities.

The project involved setting up a backend server for an Instagram Influencer Finder application, managing Node.js and npm environments, resolving system conflicts, and ensuring a fully operational development environment. All tasks were performed using the most secure and efficient methods available.

Team Members

Abdullah (amdaabdullah@gmail.com
)

Abu-Bakar (mabbakar0606@gmail.com
)

Abdul Rehman (zainyousaf99889441@gmail.com
)

These team members contributed actively to problem-solving, system setup, and ensuring smooth deployment, demonstrating their ability to stand out by addressing real-world technical challenges.

Key Achievements
Backend Server Setup

Successfully configured the server using Node.js and Express.js.

Verified server endpoints for health checks, influencer search, and engagement calculation.

Ensured the server runs reliably on localhost without errors.

Environment Cleanup and Configuration

Identified conflicts caused by multiple Node.js/npm installations.

Performed complete removal of conflicting installations, including nvm, Node.js, and npm.

Reinstalled Node.js and npm using the safest methods to avoid future conflicts.

Dependency Management

Installed and audited all npm packages for the backend project.

Addressed security vulnerabilities by recommending proper npm audit fixes.

Ensured project dependencies are up-to-date and fully operational.

Problem-Solving Skills

Diagnosed and resolved server errors, including port conflicts (EADDRINUSE) and environment PATH issues.

Applied quickest and safest solutions to system-level problems without compromising stability.

Demonstrated teamwork and coordination in executing complex tasks efficiently.

Conclusion

The project successfully demonstrates the team’s ability to solve real-time technical problems with speed, safety, and efficiency. The contributions of Abdullah Abu-Bakar and Abdul Rehman clearly illustrate their proficiency, innovation, and collaborative skills, setting them apart as capable problem-solvers in practical software development scenarios.



# Instagram Influencer Finder

A modern web application that helps you discover Instagram influencers in real-time based on filters like gender, country, industry, and follower range. The app calculates engagement rates from recent posts and allows you to export your shortlisted influencers as CSV.

## ✨ Features

- **🎯 Smart Filters**: Search by gender, country, industry/niche, and follower range
- **📊 Engagement Analysis**: Real-time calculation of engagement rates from recent posts
- **🔄 Sorting**: Sort results by engagement rate or follower count
- **✅ Shortlisting**: Select and manage your favorite influencers
- **📥 CSV Export**: Download shortlisted influencers for further analysis
- **🎮 Demo Mode**: Works out-of-the-box with realistic mock data
- **🔴 Live Mode**: Optional RapidAPI integration for real Instagram data
- **💅 Premium UI**: Modern dark theme with glassmorphism effects

## 🏗️ Architecture

### Backend (Node.js + Express)
- RESTful API with endpoints for search and engagement calculation
- Support for both demo mode (mock data) and live mode (RapidAPI)
- Rate limiting and error handling
- CORS enabled for frontend communication

### Frontend (HTML/CSS/JavaScript)
- Single-page application with three screens:
  - Welcome screen
  - Filter wizard
  - Results display
- Responsive design (desktop & mobile)
- Premium glassmorphism UI with dark theme

## 🚀 Quick Start

### Prerequisites
- Node.js 14+ installed
- Modern web browser (Chrome, Firefox, Edge, Safari)

### Local Development

1. **Clone or download this project**

2. **Start the backend server:**
   ```bash
   cd backend
   npm install
   node server.js
   ```
   The server will start on `http://localhost:3000`

3. **Open the frontend:**
   - Simply open `frontend/index.html` in your web browser
   - Or use a local server:
     ```bash
     cd frontend
     python -m http.server 8000
     # Then visit http://localhost:8000
     ```

4. **Start exploring!**
   - The app runs in DEMO mode by default with realistic mock data
   - No API key needed for demo mode

## 📚 Documentation

- [Local Setup Guide](docs/LOCAL_SETUP.md) - Detailed local development setup
- [API Setup Guide](docs/API_SETUP.md) - How to configure RapidAPI for live data
- [Deployment Guide](docs/DEPLOYMENT.md) - Deploy to free hosting platforms
- [Limitations](docs/LIMITATIONS.md) - Understanding constraints and limitations

## 🔑 Using Live Mode (Optional)

To use real Instagram data instead of mock data:

1. Get a free RapidAPI key from [rapidapi.com](https://rapidapi.com)
2. Subscribe to an Instagram API (e.g., "Instagram Bulk Profile Scrapper")
3. Copy `.env.example` to `.env` in the backend folder
4. Add your API credentials:
   ```
   MODE=live
   RAPIDAPI_KEY=your_actual_key_here
   RAPIDAPI_HOST=instagram-bulk-profile-scrapper.p.rapidapi.com
   ```
5. Restart the backend server

See [API_SETUP.md](docs/API_SETUP.md) for detailed instructions.

## 📊 How It Works

1. **Welcome Screen**: Introduction and feature overview
2. **Filter Selection**: Set your search criteria
   - Gender (male/female/both)
   - Country location
   Industry/niche keywords
   - Follower range (min/max)
3. **Real-Time Search**: Backend processes filters and returns matching influencers
4. **Results Display**: View influencers with:
   - Profile picture and bio
   - Follower count and post count
   - **Engagement rate** (calculated from recent posts)
   - Average likes and comments
5. **Selection & Export**: Shortlist influencers and export as CSV

## 🌐 Free Deployment

### Backend Options
- **Render.com** (Recommended)
- Railway.app
- Fly.io

### Frontend Options
- **Netlify** (Recommended)
- Vercel
- GitHub Pages

See [DEPLOYMENT.md](docs/DEPLOYMENT.md) for step-by-step guides.

## ⚠️ Important Notes

### Instagram API Limitations
- Instagram's official Graph API **does not support** searching arbitrary users by filters
- The app uses hashtag-based discovery and filtering
- Gender detection is based on name inference (not 100% accurate)
- Free tier quotas apply (typically 100-500 requests/month)

### Legal & Compliance
- This app respects Instagram's Terms of Service
- No bypassing of security controls or rate limits
- Uses only approved API methods
- Recommends official Meta Graph API or compliant third-party providers

See [LIMITATIONS.md](docs/LIMITATIONS.md) for full details.

## 🛠️ Tech Stack

**Backend:**
- Node.js
- Express.js
- Axios (HTTP requests)
- CORS middleware
- Express Rate Limit
- dotenv (environment variables)

**Frontend:**
- HTML5
- CSS3 (Custom properties, Flexbox, Grid)
- Vanilla JavaScript (ES6+)
- Google Fonts (Inter)

## 📝 License

MIT License - Feel free to use and modify for your projects.

## 🙏 Acknowledgments

- Mock profile images from [Pravatar](https://pravatar.cc)
- Icons and SVGs are inline custom designs
- Inspiration from modern influencer marketing platforms

## 🐛 Troubleshooting

**Backend won't start:**
- Make sure  Node.js is installed: `node --version`
- Check if port 3000 is available
- Run `npm install` in the backend folder

**Frontend can't connect to backend:**
- Ensure backend is running on `http://localhost:3000`
- Check browser console for CORS errors
- Verify `API_URL` in `frontend/js/app.js`

**No results in demo mode:**
- Demo mode has limited sample data
- Try broader filters (e.g., larger follower range)

**API errors in live mode:**
- Verify your RapidAPI key is correct
- Check if you've exceeded free tier limits
- Ensure `MODE=live` in `.env` file

## 📧 Support

For issues or questions, please:
1. Check the documentation in the `docs/` folder
2. Review [LIMITATIONS.md](docs/LIMITATIONS.md) for known constraints
3. Check the browser console for error messages

---

**Built with ❤️ for influencer marketers and content creators**
