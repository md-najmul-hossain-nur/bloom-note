const socialLinks = [
  {
    label: "Facebook",
    href: "https://www.facebook.com/najmulhossain.nur",
    icon: (
      <svg viewBox="0 0 24 24" aria-hidden="true">
        <path d="M13.5 21v-8h2.7l.4-3h-3.1V8.1c0-.9.3-1.6 1.6-1.6h1.7V3.8c-.3 0-1.3-.1-2.5-.1-2.5 0-4.2 1.5-4.2 4.3v2.1H7.3v3h2.8v8h3.4z" />
      </svg>
    ),
  },
  {
    label: "Instagram",
    href: "https://www.instagram.com/najmul_hossain_nur/?hl=en",
    icon: (
      <svg viewBox="0 0 24 24" fill="none" aria-hidden="true" strokeLinecap="round" strokeLinejoin="round">
        <rect x="3.25" y="3.25" width="17.5" height="17.5" rx="5.25" />
        <circle cx="12" cy="12" r="4.25" />
        <circle className="social-icon-dot" cx="17.75" cy="6.25" r="1.15" />
      </svg>
    ),
  },
  {
    label: "GitHub",
    href: "https://github.com/md-najmul-hossain-nur",
    icon: (
      <svg viewBox="0 0 24 24" aria-hidden="true">
        <path d="M12 .8a11.2 11.2 0 0 0-3.54 21.83c.56.1.77-.24.77-.54v-1.88c-3.12.68-3.78-1.33-3.78-1.33-.5-1.3-1.24-1.65-1.24-1.65-1.01-.7.08-.69.08-.69 1.12.08 1.71 1.15 1.71 1.15 1 1.7 2.61 1.2 3.25.92.1-.72.39-1.2.71-1.48-2.49-.28-5.11-1.24-5.11-5.53 0-1.22.44-2.22 1.15-3-.12-.28-.49-1.42.11-2.96 0 0 .94-.3 3.08 1.15a10.7 10.7 0 0 1 5.6 0c2.14-1.45 3.08-1.15 3.08-1.15.6 1.54.23 2.68.11 2.96.72.78 1.15 1.78 1.15 3.01 0 4.3-2.62 5.24-5.12 5.52.4.35.76 1.03.76 2.08v2.88c0 .3.2.65.77.54A11.2 11.2 0 0 0 12 .8z" />
      </svg>
    ),
  },
];

export function AboutMe() {
  return (
    <aside className="about-me" aria-label="About the creator">
      <div className="about-me-details">
        <span className="about-me-name">MD. Najmul Hossain Nur</span>{" "}
        <span className="about-me-separator" aria-hidden="true">•</span>{" "}
        <span>CSE Undergraduate, United International University</span>{" "}
        <span className="about-me-separator" aria-hidden="true">•</span>{" "}
        <span>Dhaka, Bangladesh</span>
      </div>
      <nav className="about-me-links" aria-label="Creator social profiles">
        {socialLinks.map((link) => (
          <a
            key={link.label}
            className={`social-${link.label.toLowerCase()}`}
            href={link.href}
            target="_blank"
            rel="noreferrer"
            aria-label={link.label}
            title={link.label}
          >
            {link.icon}
          </a>
        ))}
      </nav>
    </aside>
  );
}
