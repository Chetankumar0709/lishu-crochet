document.addEventListener("DOMContentLoaded",()=>{const root=document.documentElement,themeToggle=document.getElementById("themeToggle"),navToggler=document.querySelector(".navbar-toggler"),navMenu=document.getElementById("navMenu");let storedTheme=null;try{storedTheme=localStorage.getItem("lishu-theme")}catch{}if(storedTheme)root.dataset.theme=storedTheme;const updateThemeIcon=()=>{const icon=themeToggle?.querySelector("i");if(icon)icon.className=root.dataset.theme==="dark"?"bi bi-sun":"bi bi-moon-stars"};updateThemeIcon();navToggler?.addEventListener("click",()=>{const expanded=navToggler.getAttribute("aria-expanded")==="true";navToggler.setAttribute("aria-expanded",String(!expanded));navMenu?.classList.toggle("show",!expanded)});navMenu?.querySelectorAll(".nav-link").forEach(link=>link.addEventListener("click",()=>{navMenu.classList.remove("show");navToggler?.setAttribute("aria-expanded","false")}));themeToggle?.addEventListener("click",()=>{root.dataset.theme=root.dataset.theme==="dark"?"light":"dark";try{localStorage.setItem("lishu-theme",root.dataset.theme)}catch{}updateThemeIcon()});const nav=document.getElementById("mainNav"),backToTop=document.getElementById("backToTop"),onScroll=()=>{nav?.classList.toggle("scrolled",window.scrollY>30);backToTop?.classList.toggle("visible",window.scrollY>500)};window.addEventListener("scroll",onScroll,{passive:true});onScroll();document.querySelectorAll(".category-pill").forEach(button=>button.addEventListener("click",()=>{document.querySelectorAll(".category-pill").forEach(item=>item.classList.remove("active"));button.classList.add("active");const filter=button.dataset.filter;document.querySelectorAll(".product-item").forEach(item=>{item.style.display=filter==="all"||item.classList.contains(filter)?"":"none"})}));const year=document.getElementById("current-year");if(year)year.textContent=String(new Date().getFullYear())});

document.addEventListener("DOMContentLoaded", () => {
  const measurementId = "G-9Q0ME94VM5";
  const consentKey = "lishu-analytics-consent";
  let consent = "pending";
  let analyticsInitialized = false;

  try {
    consent = localStorage.getItem(consentKey) || "pending";
  } catch (error) {
    console.warn("Unable to read analytics consent preference.", error);
  }

  const banner = document.createElement("section");
  banner.className = "analytics-consent";
  banner.id = "analytics-consent-banner";
  banner.hidden = true;
  banner.setAttribute("role", "region");
  banner.setAttribute("aria-label", "Analytics consent");
  banner.innerHTML = '<p class="analytics-consent-copy">We use Google Analytics to understand site visits and product interest. Analytics runs only if you accept. <a href="privacy-policy.html">Privacy policy</a></p><div class="analytics-consent-actions"><button class="analytics-consent-accept" type="button">Accept analytics</button><button class="analytics-consent-reject" type="button">Reject</button></div>';

  const showBanner = () => {
    banner.hidden = false;
  };
  const startAnalytics = () => {
    if (!analyticsInitialized) {
      window.dataLayer = window.dataLayer || [];
      window.gtag = window.gtag || function () {
        window.dataLayer.push(arguments);
      };
      window.gtag("consent", "default", { analytics_storage: "denied" });
      window.gtag("js", new Date());
      window.gtag("consent", "update", { analytics_storage: "granted" });
      window.gtag("config", measurementId, {
        allow_google_signals: false,
        allow_ad_personalization_signals: false
      });

      const script = document.createElement("script");
      script.async = true;
      script.src = `https://www.googletagmanager.com/gtag/js?id=${measurementId}`;
      script.onerror = () => console.error("Unable to load the Google Analytics tag.");
      document.head.appendChild(script);
      analyticsInitialized = true;
    } else {
      window.gtag("consent", "update", { analytics_storage: "granted" });
      window.gtag("event", "page_view", {
        page_title: document.title,
        page_location: window.location.href,
        page_path: `${window.location.pathname}${window.location.search}`
      });
    }
  };
  const saveConsent = (choice) => {
    consent = choice;
    try {
      localStorage.setItem(consentKey, choice);
    } catch (error) {
      console.warn("Unable to save analytics consent preference.", error);
    }

    if (choice === "accepted") {
      startAnalytics();
    } else if (analyticsInitialized) {
      window.gtag("consent", "update", { analytics_storage: "denied" });
    }
    banner.hidden = true;
  };

  banner.querySelector(".analytics-consent-accept").addEventListener("click", () => {
    saveConsent("accepted");
  });
  banner.querySelector(".analytics-consent-reject").addEventListener("click", () => {
    saveConsent("rejected");
  });
  document.body.appendChild(banner);

  const preferencesButton = document.createElement("button");
  preferencesButton.className = "analytics-preferences";
  preferencesButton.type = "button";
  preferencesButton.textContent = "Cookie preferences";
  preferencesButton.addEventListener("click", () => {
    consent = "pending";
    try {
      localStorage.setItem(consentKey, consent);
    } catch (error) {
      console.warn("Unable to save analytics consent preference.", error);
    }
    if (analyticsInitialized) {
      window.gtag("consent", "update", { analytics_storage: "denied" });
    }
    showBanner();
    banner.querySelector(".analytics-consent-accept").focus();
  });
  document.querySelector(".footer-bottom")?.appendChild(preferencesButton);

  document.addEventListener("click", (event) => {
    const target = event.target;
    const orderLink = target instanceof Element ? target.closest("a.whatsapp-order") : null;
    if (!orderLink || consent !== "accepted" || typeof window.gtag !== "function") {
      return;
    }

    const product = orderLink.closest(".product-item");
    const name = product?.querySelector(".product-body h3")?.textContent.trim();
    if (!product || !name) {
      return;
    }

    const category = product.querySelector(".product-category")?.textContent.trim();
    const priceText = product.querySelector(".price")?.textContent || "";
    const parsedPrice = Number.parseFloat(priceText.replace(/[^\d.]/g, ""));
    const item = {
      item_id: product.id.replace(/^product-/, ""),
      item_name: name
    };
    if (category) {
      item.item_category = category;
    }
    if (Number.isFinite(parsedPrice)) {
      item.price = parsedPrice;
    }

    window.gtag("event", "select_item", {
      item_list_name: "Product catalogue",
      currency: "INR",
      items: [item]
    });
    window.gtag("event", "whatsapp_click", {
      product_id: item.item_id,
      product_name: name,
      product_category: category,
      link_url: orderLink.href
    });
  });

  if (consent === "accepted") {
    startAnalytics();
  } else if (consent !== "rejected") {
    showBanner();
  }
});
