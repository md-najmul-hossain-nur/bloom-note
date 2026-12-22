const socialLinks = [
  { label: "Facebook", href: "https://www.facebook.com/najmulhossain.nur" },
  { label: "Instagram", href: "https://www.instagram.com/najmul_hossain_nur/?hl=en" },
  { label: "GitHub", href: "https://github.com/md-najmul-hossain-nur" },
];

export function AboutMe() {
  return (
    <aside className="about-me" aria-label="About the creator">
      <div className="about-me-copy">
        <span className="eyebrow">ABOUT ME</span>
        <strong>Md. Najmul Hossain Nur</strong>
      </div>
      <nav className="about-me-links" aria-label="Creator social profiles">
        {socialLinks.map((link) => (
          <a key={link.label} href={link.href} target="_blank" rel="noreferrer">
            {link.label}<span aria-hidden="true"> ↗</span>
          </a>
        ))}
      </nav>
    </aside>
  );
}
