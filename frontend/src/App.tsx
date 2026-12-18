import { useEffect, useState } from "react";
import { useTranslation } from "react-i18next";

import i18n from "./i18n";
import { API_BASE_URL, APP_NAME } from "./config";

document.title = APP_NAME;

export default function App() {
  const { t } = useTranslation();
  const [health, setHealth] = useState<string>("...");

  useEffect(() => {
    void fetch(`${API_BASE_URL}/api/health`)
      .then((response) => response.json())
      .then((data: { status: string }) => setHealth(data.status))
      .catch(() => setHealth("unavailable"));
  }, []);

  const setLanguage = (language: "en" | "ar") => {
    void i18n.changeLanguage(language);
    document.documentElement.lang = language;
    document.documentElement.dir = language === "ar" ? "rtl" : "ltr";
  };

  return (
    <main>
      <h1>{t("app.name")}</h1>
      <p>{t("app.tagline")}</p>
      <div className="controls">
        <button type="button" onClick={() => setLanguage("en")}>English</button>
        <button type="button" onClick={() => setLanguage("ar")}>العربية</button>
      </div>
      <p>{t("app.health")}: <strong>{health}</strong></p>
      <span className="sr-only">{APP_NAME}</span>
    </main>
  );
}
