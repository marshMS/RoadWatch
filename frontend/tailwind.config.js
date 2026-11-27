
/** @type {import('tailwindcss').Config} */
module.exports = {
  content: [
    "./src/**/*.{js,jsx,ts,tsx}",
  ],
  presets: [require("nativewind/preset")],
  theme: {
    extend: {
      // Used by the login, sign up and side panel screens; same values as src/theme/colors.ts
      colors: {
        navy: "#123B5D",
        action: { DEFAULT: "#166BDB", pressed: "#1259BD", tint: "#E8F1FE" },
        surface: "#F7FAFC",
        card: "#FFFFFF",
        ink: "#172B4D",
        muted: "#52606D",
        field: "#C5D2E0",
        disabled: { DEFAULT: "#9AA5B1", bg: "#E4E9EF" },
        success: { tint: "#E7F6EC", ink: "#14683A" },
        warning: { tint: "#FFF4DE", ink: "#8A5300" },
        danger: { DEFAULT: "#D92D20", tint: "#FEECEB", ink: "#A3261B" },
        offline: "#1F2D3D",
      },
      borderRadius: { field: "10px", btn: "12px" },
      fontSize: {
        "title-l": ["22px", "28px"],
        "title-m": ["17px", "22px"],
        body: ["15px", "22px"],
        small: ["13px", "18px"],
        caption: ["12px", "16px"],
      },
    },
  },
  plugins: [],
};
