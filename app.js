(() => {
  // Optional override if hosting static frontend separately from the Render API:
  // window.PORTFOLIO_API_BASE = "https://your-render-service.onrender.com";
  const API_BASE = (window.PORTFOLIO_API_BASE || "").replace(/\/$/, "");
  const isFileProtocol = window.location.protocol === "file:";

  const modal = document.getElementById("project-modal");
  const modalBody = document.getElementById("modal-body");
  const modalLinks = document.getElementById("modal-links");
  const modalViews = document.getElementById("modal-project-views");
  const modalClose = document.getElementById("modal-close");
  let opener = null;

  const setText = (id, text) => {
    const el = document.getElementById(id);
    if (el && text !== undefined && text !== null) el.textContent = text;
  };

  const escapeHtml = (value) => {
    const div = document.createElement("div");
    div.textContent = value ?? "";
    return div.innerHTML;
  };

  const closeModal = () => {
    if (!modal) return;
    modal.hidden = true;
    opener?.focus();
  };

  const openModalFromProject = async (project, triggerBtn, cardEl) => {
    opener = triggerBtn;
    setText("modal-project-index", project.num_label);
    setText("modal-project-title", project.title);
    setText("modal-project-subtitle", project.subtitle);

    if (modalViews) {
      if (typeof project.views_count === "number") {
        modalViews.textContent = `${project.views_count} views`;
        modalViews.hidden = false;
      } else {
        modalViews.hidden = true;
      }
    }

    const techItems = (project.tech_stack || [])
      .map((item) => `<li>${escapeHtml(item)}</li>`)
      .join("");

    modalBody.innerHTML = `
      <h4>Project Overview</h4>
      <p>${escapeHtml(project.overview)}</p>
      <h4>Tech Stack</h4>
      <ul class="tech-list">${techItems}</ul>
      <h4>Methodology</h4>
      <p>${escapeHtml(project.methodology)}</p>
      <h4>Result</h4>
      <p>${escapeHtml(project.result)}</p>
    `;

    const links = [];
    if (project.github_url) {
      links.push(
        `<a href="${escapeHtml(project.github_url)}" target="_blank" rel="noopener">View on GitHub</a>`
      );
    }
    if (project.demo_url) {
      links.push(
        `<a href="${escapeHtml(project.demo_url)}" target="_blank" rel="noopener">Live Demo / Report</a>`
      );
    }
    modalLinks.innerHTML = links.join("");

    modal.hidden = false;
    modalClose?.focus();

    if (!isFileProtocol && project.id) {
      try {
        const res = await fetch(`${API_BASE}/api/projects/${project.id}/view`, {
          method: "POST",
        });
        if (res.ok) {
          const data = await res.json();
          project.views_count = data.views_count;
          if (modalViews) {
            modalViews.textContent = `${data.views_count} views`;
            modalViews.hidden = false;
          }
          const badge = cardEl?.querySelector("[data-views-badge]");
          if (badge) {
            badge.textContent = `${data.views_count} views`;
            badge.hidden = false;
          }
        }
      } catch {
        // Ignore view tracking error when running statically
      }
    }
  };

  const bindStaticProjectModals = () => {
    document.querySelectorAll(".open-project:not([data-bound='true'])").forEach((btn) => {
      if (btn.id === "contact-submit") return;
      btn.dataset.bound = "true";
      btn.addEventListener("click", () => {
        const card = btn.closest(".project");
        if (!card) return;
        opener = btn;
        setText("modal-project-index", card.querySelector(".num")?.textContent || "");
        setText("modal-project-title", card.querySelector("h3")?.textContent || "");
        setText("modal-project-subtitle", card.querySelector("p")?.textContent || "");
        if (modalViews) modalViews.hidden = true;
        const tpl = card.querySelector("template");
        if (tpl) modalBody.replaceChildren(tpl.content.cloneNode(true));
        const num = card.querySelector(".num")?.textContent?.trim();
        const githubHref = document.getElementById("github-link")?.getAttribute("href") || "https://github.com/SibinZion07";
        modalLinks.innerHTML = ["01", "02"].includes(num)
          ? `<a href="${escapeHtml(githubHref)}" target="_blank" rel="noopener">View on GitHub</a>`
          : "";
        modal.hidden = false;
        modalClose?.focus();
      });
    });
  };

  modalClose?.addEventListener("click", closeModal);
  modal?.addEventListener("click", (e) => {
    if (e.target === modal) closeModal();
  });
  document.addEventListener("keydown", (e) => {
    if (e.key === "Escape" && modal && !modal.hidden) closeModal();
  });

  // Portrait image fallback
  const img = document.getElementById("profile-image");
  const attachImageFallback = (imageEl, fallbackInitials = "SZ") => {
    if (!imageEl) return;
    const useInitials = () => {
      const d = document.createElement("div");
      d.className = "initials";
      d.textContent = fallbackInitials;
      imageEl.replaceWith(d);
    };
    imageEl.addEventListener("error", useInitials, { once: true });
    if (imageEl.complete && !imageEl.naturalWidth) useInitials();
  };
  attachImageFallback(img, "SZ");

  // Navigation drawer & active scroll spy
  const toggle = document.getElementById("nav-toggle");
  const menu = document.getElementById("primary-nav");
  toggle?.addEventListener("click", () => {
    const isOpen = menu.classList.toggle("open");
    toggle.setAttribute("aria-expanded", String(isOpen));
  });

  const links = document.querySelectorAll(".nav-link");
  links.forEach((link) => {
    link.addEventListener("click", () => {
      menu?.classList.remove("open");
      toggle?.setAttribute("aria-expanded", "false");
    });
  });

  if ("IntersectionObserver" in window) {
    const observer = new IntersectionObserver(
      (entries) => {
        entries.forEach((entry) => {
          if (entry.isIntersecting) {
            links.forEach((l) =>
              l.classList.toggle("is-active", l.dataset.section === entry.target.id)
            );
          }
        });
      },
      { rootMargin: "-40% 0px -55% 0px" }
    );
    document.querySelectorAll("[data-observe]").forEach((sec) => observer.observe(sec));
  }

  // Hydrate portfolio from FastAPI + PostgreSQL when backend is available
  const hydrateFromApi = (data) => {
    const { profile, goals, education, interests, projects, skills, internships, certifications } = data;

    if (profile) {
      document.title = `${profile.cover_name} | Data Science Portfolio`;
      setText("cover-name", profile.cover_name);
      setText("cover-tagline", profile.cover_tagline);
      setText("cover-url", profile.cover_location);
      setText("profile-greeting", profile.greeting);
      setText("profile-role", profile.role);
      setText("profile-caption", profile.cover_name);
      setText("goals-intro", profile.goals_intro);
      setText("interest-intro", profile.interests_intro);
      setText("skills-intro", profile.skills_intro);
      setText("internships-intro", profile.internships_intro);
      setText("contact-note", profile.contact_note);
      setText("edu-highlight", `CGPA ${profile.cgpa}`);

      const aboutWrap = document.getElementById("profile-about");
      if (aboutWrap) {
        aboutWrap.innerHTML = `<p>${escapeHtml(profile.about_p1)}</p><p>${escapeHtml(profile.about_p2)}</p>`;
      }

      const currentImg = document.getElementById("profile-image");
      if (currentImg && profile.image_url) {
        currentImg.src = profile.image_url;
        currentImg.alt = profile.cover_name;
      }

      const contactCol = document.getElementById("contact-links");
      if (contactCol) {
        contactCol.innerHTML = `
          <a href="mailto:${escapeHtml(profile.email)}">${escapeHtml(profile.email)}</a>
          <a id="linkedin-link" href="${escapeHtml(profile.linkedin_url)}" target="_blank" rel="noopener">LinkedIn</a>
          <a id="github-link" href="${escapeHtml(profile.github_url)}" target="_blank" rel="noopener">GitHub</a>
          <span id="contact-location">${escapeHtml(profile.location)}</span>
        `;
      }

      const visitorEl = document.getElementById("visitor-counter");
      if (visitorEl && typeof profile.visitor_count === "number") {
        visitorEl.textContent = `${profile.visitor_count} portfolio visits`;
        visitorEl.hidden = false;
      }
    }

    if (Array.isArray(goals) && goals.length) {
      const goalsEl = document.getElementById("goals-list");
      if (goalsEl) {
        goalsEl.innerHTML = goals
          .map(
            (g) => `
            <article class="card">
              <span class="num">${escapeHtml(g.num_label)}</span>
              <h3>${escapeHtml(g.title)}</h3>
              <p>${escapeHtml(g.description)}</p>
            </article>`
          )
          .join("");
      }
    }

    if (Array.isArray(education) && education.length) {
      const eduEl = document.getElementById("education-list");
      if (eduEl) {
        eduEl.innerHTML = education
          .map(
            (ed) => `
            <article class="card">
              <h3>${escapeHtml(ed.degree)}</h3>
              <p>${escapeHtml(ed.institution)}<br>
                <span class="lead-role">${escapeHtml(ed.period)} &bull; CGPA ${escapeHtml(ed.cgpa)}</span>
              </p>
              <h4>Relevant Coursework</h4>
              <ul class="tech-list">${(ed.coursework || [])
                .map((c) => `<li>${escapeHtml(c)}</li>`)
                .join("")}</ul>
            </article>`
          )
          .join("");
      }
    }

    if (Array.isArray(interests) && interests.length) {
      const intEl = document.getElementById("interest-list");
      if (intEl) {
        intEl.innerHTML = interests
          .map(
            (item) => `
            <article class="card">
              <span class="num">${escapeHtml(item.num_label)}</span>
              <h3>${escapeHtml(item.title)}</h3>
              <p>${escapeHtml(item.description)}</p>
            </article>`
          )
          .join("");
      }
    }

    if (Array.isArray(projects) && projects.length) {
      const projGrid = document.getElementById("projects-grid");
      if (projGrid) {
        projGrid.innerHTML = "";
        projects.forEach((proj) => {
          const card = document.createElement("article");
          card.className = "card project";
          card.dataset.projectId = String(proj.id);
          card.innerHTML = `
            <div class="project-card-top">
              <span class="num">${escapeHtml(proj.num_label)}</span>
              <span class="project-views" data-views-badge>${proj.views_count} views</span>
            </div>
            <h3>${escapeHtml(proj.title)}</h3>
            <p>${escapeHtml(proj.subtitle)}</p>
            <button type="button" class="open-project">View details</button>
          `;
          const btn = card.querySelector(".open-project");
          btn.addEventListener("click", () => openModalFromProject(proj, btn, card));
          projGrid.appendChild(card);
        });
      }
    }

    if (Array.isArray(skills) && skills.length) {
      const skillsEl = document.getElementById("skills-grid");
      if (skillsEl) {
        skillsEl.innerHTML = skills
          .map(
            (cat) => `
            <div class="card">
              <h3>${escapeHtml(cat.category)}</h3>
              <ul class="tech-list">${(cat.skills || [])
                .map((s) => `<li>${escapeHtml(s)}</li>`)
                .join("")}</ul>
            </div>`
          )
          .join("");
      }
    }

    if (Array.isArray(internships) && internships.length) {
      const intList = document.getElementById("internships-list");
      if (intList) {
        intList.innerHTML = internships
          .map((intern) => {
            const bulletsHtml =
              intern.bullets && intern.bullets.length
                ? `<ul>${intern.bullets.map((b) => `<li>${escapeHtml(b)}</li>`).join("")}</ul>`
                : "";
            return `
              <article class="intern">
                <span class="num">${escapeHtml(intern.year)}</span>
                <div>
                  <h3>${escapeHtml(intern.role)}</h3>
                  <p class="lead-role">${escapeHtml(intern.organization)}</p>
                  ${bulletsHtml}
                </div>
              </article>`;
          })
          .join("");
      }
    }

    if (Array.isArray(certifications) && certifications.length) {
      const certGrid = document.getElementById("certifications-grid");
      if (certGrid) {
        certGrid.innerHTML = certifications
          .map(
            (cert) => `
            <article class="card">
              <h3>${escapeHtml(cert.title)}</h3>
              <p>${escapeHtml(cert.issuer)}<br><span class="lead-role">${escapeHtml(cert.issued_date)}</span></p>
            </article>`
          )
          .join("");
      }
    }
  };

  // Contact form submission
  const contactForm = document.getElementById("contact-form");
  const contactStatus = document.getElementById("contact-status");
  const contactSubmit = document.getElementById("contact-submit");

  contactForm?.addEventListener("submit", async (e) => {
    e.preventDefault();
    if (!contactStatus) return;

    if (isFileProtocol) {
      contactStatus.className = "form-status is-error";
      contactStatus.textContent = "Run the FastAPI server to send messages (or email sibinzionc0727@gmail.com directly).";
      return;
    }

    const payload = {
      name: document.getElementById("contact-name").value.trim(),
      email: document.getElementById("contact-email").value.trim(),
      subject: document.getElementById("contact-subject").value.trim(),
      message: document.getElementById("contact-message").value.trim(),
    };

    if (!payload.name || !payload.email || !payload.subject || !payload.message) {
      contactStatus.className = "form-status is-error";
      contactStatus.textContent = "Please fill in all fields.";
      return;
    }

    contactSubmit.disabled = true;
    contactStatus.className = "form-status";
    contactStatus.textContent = "Sending...";

    try {
      const res = await fetch(`${API_BASE}/api/contact`, {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify(payload),
      });
      if (!res.ok) {
        const err = await res.json().catch(() => ({}));
        throw new Error(err.detail?.[0]?.msg || err.detail || "Unable to send message.");
      }
      contactForm.reset();
      contactStatus.className = "form-status is-success";
      contactStatus.textContent = "Message received! Sibin will get back to you soon.";
    } catch (err) {
      contactStatus.className = "form-status is-error";
      contactStatus.textContent = err.message || "Could not send message right now.";
    } finally {
      contactSubmit.disabled = false;
    }
  });

  // Bind static fallbacks immediately, then upgrade from FastAPI if reachable
  bindStaticProjectModals();

  if (!isFileProtocol) {
    (async () => {
      try {
        const portfolioRes = await fetch(`${API_BASE}/api/portfolio`);
        if (portfolioRes.ok) {
          const portfolioData = await portfolioRes.json();
          hydrateFromApi(portfolioData);
        }

        if (!sessionStorage.getItem("portfolio_visit_recorded")) {
          const visitRes = await fetch(`${API_BASE}/api/visit`, { method: "POST" });
          if (visitRes.ok) {
            const visitData = await visitRes.json();
            sessionStorage.setItem("portfolio_visit_recorded", "1");
            const visitorEl = document.getElementById("visitor-counter");
            if (visitorEl && typeof visitData.visitor_count === "number") {
              visitorEl.textContent = `${visitData.visitor_count} portfolio visits`;
              visitorEl.hidden = false;
            }
          }
        }
      } catch {
        // Static fallback stays active if API is unavailable (e.g., GitHub Pages without API URL)
      }
    })();
  }
})();
