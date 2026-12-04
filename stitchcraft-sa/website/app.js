(function () {
  "use strict";

  const WA_NUMBER = "27672965711";

  function formatZAR(amount) {
    return "R" + Math.round(amount).toLocaleString("en-ZA");
  }

  function showToast(msg) {
    const toast = document.getElementById("site-toast");
    if (!toast) return;
    toast.textContent = msg;
    toast.classList.add("show");
    clearTimeout(window.__scToastTimer);
    window.__scToastTimer = setTimeout(() => toast.classList.remove("show"), 2600);
  }

  // 1. Mobile Navigation Drawer
  const menuBtn = document.getElementById("menu-toggle");
  const drawer = document.getElementById("mobile-drawer");
  if (menuBtn && drawer) {
    menuBtn.addEventListener("click", () => {
      const isOpen = drawer.classList.toggle("open");
      menuBtn.setAttribute("aria-expanded", String(isOpen));
    });
    drawer.querySelectorAll("a").forEach((link) => {
      link.addEventListener("click", () => {
        drawer.classList.remove("open");
        menuBtn.setAttribute("aria-expanded", "false");
      });
    });
  }

  // 2. Interactive TGCSA Hospitality Room Risk Diagnostic
  const riskCheckboxes = document.querySelectorAll(".js-risk-check");
  const riskTitle = document.getElementById("risk-result-title");
  const riskBody = document.getElementById("risk-result-body");
  const riskWaBtn = document.getElementById("risk-wa-btn");

  function updateRiskDiagnostic() {
    if (!riskTitle || !riskBody || !riskWaBtn) return;
    const selected = [];
    let retrofitCount = 0;
    let replaceCount = 0;

    riskCheckboxes.forEach((cb) => {
      if (cb.checked) {
        selected.push(cb.dataset.label);
        if (cb.dataset.mode === "retrofit") retrofitCount++;
        if (cb.dataset.mode === "replace") replaceCount++;
      }
    });

    if (selected.length === 0) {
      riskTitle.textContent = "Tick any room issues above to see the lowest-cost fix";
      riskBody.textContent =
        "Most Overberg guesthouse rooms do not need complete curtain replacement — adding detachable 3-pass blockout lining or re-heading healthy face fabric often solves light leaks and TGCSA grading deductions at 40%–55% less cost.";
      const defaultMsg =
        "Hi Ian, I run accommodation in the Overberg and would like to enquire about a 15-Minute Room Textile Audit.";
      riskWaBtn.href = "https://wa.me/" + WA_NUMBER + "?text=" + encodeURIComponent(defaultMsg);
      return;
    }

    if (replaceCount === 0 && retrofitCount > 0) {
      riskTitle.textContent =
        selected.length + " issue(s) flagged — Ideal candidate for Cost-Saving Retrofit / Repair";
      riskBody.textContent =
        "Good news: when face fabric is still structurally sound, StitchCraft SA can retrofit detachable 3-pass blockout lining, replace sun-brittle header tape, or re-hem drops between guest bookings without buying all-new face fabric.";
    } else if (retrofitCount > 0 && replaceCount > 0) {
      riskTitle.textContent =
        selected.length + " issue(s) flagged — Blended Tiered Plan Recommended (Repair + Selective Replace)";
      riskBody.textContent =
        "Recommended approach: rescue structurally sound curtains with 3-pass blockout retrofits, and prioritize UV-hardy replacement fabrics or zip-off stoep covers only on sun-damaged coastal windows.";
    } else {
      riskTitle.textContent =
        selected.length + " issue(s) flagged — Coastal-Grade Replacement Recommended";
      riskBody.textContent =
        "Where coastal salt, UV rot, or rusted eyelets have weakened the face fabric, replacing with non-corrosive taped headers, UV-stabilised thread, and detachable 3-pass blockout protects TGCSA grading and extends room life.";
    }

    const msg =
      "Hi Ian, I checked our rooms on the StitchCraft SA website and flagged: " +
      selected.join("; ") +
      ". Could we arrange a 15-Minute Room Textile Audit or photo quote?";
    riskWaBtn.href = "https://wa.me/" + WA_NUMBER + "?text=" + encodeURIComponent(msg);
  }

  riskCheckboxes.forEach((cb) => cb.addEventListener("change", updateRiskDiagnostic));
  updateRiskDiagnostic();

  // 3. Interactive Curtain, Blind, Cushion & Alteration Budget Estimator
  const estProject = document.getElementById("est-project");
  const estWidth = document.getElementById("est-width");
  const estDrop = document.getElementById("est-drop");
  const estQty = document.getElementById("est-qty");
  const estFullness = document.getElementById("est-fullness");
  const estLining = document.getElementById("est-lining");
  const estSupply = document.getElementById("est-supply");
  const estRoute = document.getElementById("est-route");
  const estCustomKmWrap = document.getElementById("est-km-wrap");
  const estCustomKm = document.getElementById("est-km");
  const dimensionFields = document.getElementById("est-dimension-fields");

  const outRange = document.getElementById("out-range");
  const outFabric = document.getElementById("out-fabric");
  const outDrops = document.getElementById("out-drops");
  const outLabour = document.getElementById("out-labour");
  const outMaterials = document.getElementById("out-materials");
  const outTravel = document.getElementById("out-travel");
  const outDeposit = document.getElementById("out-deposit");
  const outWaBtn = document.getElementById("out-wa-btn");
  const outCopyBtn = document.getElementById("out-copy-btn");

  let latestSpecSummary = "";

  function updateEstimator() {
    if (!estProject || !outRange) return;

    const project = estProject.value;
    const widthMm = Math.max(300, Number(estWidth.value) || 2200);
    const dropMm = Math.max(300, Number(estDrop.value) || 2250);
    const qty = Math.max(1, Math.min(40, Math.round(Number(estQty.value) || 1)));
    const fullness = Number(estFullness.value) || 2.0;
    const lining = estLining.value;
    const supply = estSupply.value;
    const route = estRoute.value;

    if (estCustomKmWrap) {
      estCustomKmWrap.style.display = route === "custom_km" ? "block" : "none";
    }
    if (dimensionFields) {
      dimensionFields.style.display = project === "alteration" ? "none" : "grid";
    }

    // Travel calculation (SARS R4.95/km outside Bredasdorp; R0 Bredasdorp; R95 shared Thursday coastal slot)
    let travelCost = 0;
    let routeLabel = "Bredasdorp Workshop / Town (R0)";
    if (route === "coastal_shared") {
      travelCost = 95;
      routeLabel = "Shared Thursday Coastal Route (Arniston / Struisbaai / L'Agulhas)";
    } else if (route === "napier") {
      travelCost = Math.round(34 * 4.95); // ~34km return Bredasdorp-Napier
      routeLabel = "Napier Direct Visit (34km return @ R4.95/km)";
    } else if (route === "custom_km") {
      const km = Math.max(5, Number(estCustomKm.value) || 68);
      travelCost = Math.round(km * 4.95);
      routeLabel = "Dedicated Site Trip (" + km + "km return @ R4.95/km)";
    }

    const hourlyRate = 220; // Blended R220/hr ZAR workshop rate
    let dropsPerItem = 1;
    let totalDrops = qty;
    let mainFabricMetres = 0;
    let labourZAR = 0;
    let materialsZAR = 0;
    let fabricRowText = "";
    let dropsRowText = "";

    const cutLengthM = (dropMm + 250) / 1000; // +250mm header & double bottom hem allowance

    if (project === "curtains") {
      dropsPerItem = Math.max(2, Math.ceil((widthMm * fullness) / 1370));
      totalDrops = dropsPerItem * qty;
      mainFabricMetres = Math.ceil(totalDrops * cutLengthM * 10) / 10;

      // Labour: ~1.15 hr per lined drop (or 0.85 hr unlined)
      const hrsPerDrop = lining === "none" ? 0.85 : 1.15;
      labourZAR = Math.max(220, totalDrops * hrsPerDrop * hourlyRate);

      // Lining + header tape/hooks/UV thread consumables + 15% material handling margin
      let liningPerM = 0;
      if (lining === "blockout3") liningPerM = 135;
      else if (lining === "polycotton") liningPerM = 78;

      const tapeMetres = ((widthMm * fullness) / 1000) * qty;
      const consumables = totalDrops * 38 + tapeMetres * 18;
      let rawMaterials = mainFabricMetres * liningPerM + consumables;

      if (supply === "supply_fabric") {
        rawMaterials += mainFabricMetres * 245; // Mid-range practical coastal-blend allowance
      }
      materialsZAR = rawMaterials * 1.15;
      fabricRowText = mainFabricMetres.toFixed(1) + " m (140cm roll width)";
      dropsRowText = totalDrops + " drops (" + dropsPerItem + " per window × " + qty + ")";
    } else if (project === "retrofit_blockout") {
      dropsPerItem = Math.max(2, Math.ceil((widthMm * fullness) / 1370));
      totalDrops = dropsPerItem * qty;
      mainFabricMetres = Math.ceil(totalDrops * ((dropMm + 140) / 1000) * 10) / 10;

      labourZAR = Math.max(200, totalDrops * 0.75 * hourlyRate);
      const rawLining = mainFabricMetres * 135 + totalDrops * 32; // 3-pass blockout + detachable tape/hooks
      materialsZAR = rawLining * 1.15;
      fabricRowText = mainFabricMetres.toFixed(1) + " m 3-Pass Blockout Lining";
      dropsRowText = totalDrops + " lining panels (" + qty + " window(s))";
    } else if (project === "roman_blind") {
      const blindAreaSqm = (widthMm / 1000) * (dropMm / 1000);
      dropsPerItem = Math.max(1, Math.ceil(widthMm / 1320));
      totalDrops = dropsPerItem * qty;
      mainFabricMetres = Math.ceil(totalDrops * ((dropMm + 300) / 1000) * 10) / 10;

      labourZAR = qty * Math.max(2.2, 1.8 + blindAreaSqm * 0.75) * hourlyRate;
      const liningRate = lining === "blockout3" ? 135 : lining === "polycotton" ? 78 : 0;
      let rawMat =
        mainFabricMetres * liningRate +
        qty * (195 + (widthMm / 1000) * 120); // Roman headrail/rods/cord-lock hardware
      if (supply === "supply_fabric") {
        rawMat += mainFabricMetres * 255;
      }
      materialsZAR = rawMat * 1.15;
      fabricRowText = mainFabricMetres.toFixed(1) + " m face fabric";
      dropsRowText = qty + " tailored Roman blind(s)";
    } else if (project === "cushion") {
      // Width = length mm, Drop = depth mm
      // Top + bottom panels side by side across a 140cm roll when depth allows, plus boxing/zip strip
      const panelsFitAcross = dropMm * 2 + 100 <= 1400;
      const lengthM = (widthMm + 100) / 1000;
      const perCushionM = Math.max(0.6, (panelsFitAcross ? lengthM : lengthM * 2) + 0.3);
      mainFabricMetres = Math.ceil(perCushionM * qty * 10) / 10;
      const isBench = widthMm >= 1000;
      const hrsEach = isBench ? 1.85 : 0.95;
      labourZAR = Math.max(180, qty * hrsEach * hourlyRate);

      let rawMat = qty * (isBench ? 115 : 58); // Heavy-duty concealed zip, piping cord & UV thread
      if (supply === "supply_fabric") {
        rawMat += mainFabricMetres * 265; // Outdoor/stoep canvas allowance
      }
      materialsZAR = rawMat * 1.15;
      fabricRowText = mainFabricMetres.toFixed(1) + " m canvas/upholstery fabric";
      dropsRowText = qty + (isBench ? " bench squab cover(s)" : " piped scatter/box cover(s)");
    } else {
      // Scheduled Batch Alterations (Tue/Fri, min R120)
      labourZAR = Math.max(120, qty * 145);
      materialsZAR = qty * 22;
      fabricRowText = "Garment / household item supplied by client";
      dropsRowText = qty + " batch alteration / repair item(s) (Min R120)";
    }

    const baseTotal = labourZAR + materialsZAR + travelCost;
    const lowEst = Math.round((baseTotal * 0.94) / 10) * 10;
    const highEst = Math.round((baseTotal * 1.08) / 10) * 10;

    // Cash-first deposit rule: 100% materials/travel + 50% labour upfront
    const upfrontDeposit = materialsZAR + travelCost + labourZAR * 0.5;
    const completionBalance = labourZAR * 0.5;

    outRange.textContent = formatZAR(lowEst) + " – " + formatZAR(highEst);
    outFabric.textContent = fabricRowText;
    outDrops.textContent = dropsRowText;
    outLabour.textContent = formatZAR(labourZAR);
    outMaterials.textContent =
      supply === "cmt" && project !== "retrofit_blockout" && project !== "alteration"
        ? formatZAR(materialsZAR) + " (linings/trims; CMT own fabric)"
        : formatZAR(materialsZAR);
    outTravel.textContent = travelCost === 0 ? "R0 (Bredasdorp)" : formatZAR(travelCost);
    outDeposit.textContent = project === "alteration"
      ? "Alterations are paid on collection (minimum R120 per order). Drop off by Monday or Thursday for the Tuesday or Friday batch."
      : "Upfront booking deposit: ~" +
      formatZAR(upfrontDeposit) +
      " (100% materials + 50% make) · Balance on completion: ~" +
      formatZAR(completionBalance);

    const projectLabel = estProject.options[estProject.selectedIndex].text;
    const liningLabel = estLining.options[estLining.selectedIndex].text;
    const supplyLabel = estSupply.options[estSupply.selectedIndex].text;

    latestSpecSummary =
      "Hi Ian (StitchCraft SA), please confirm a formal written quote for:\n" +
      "• Service: " + projectLabel + "\n" +
      (project !== "alteration"
        ? "• Dimensions: " + widthMm + "mm (W) × " + dropMm + "mm (Drop/Depth) × Qty " + qty + "\n" +
          "• Fullness / Lining: " + fullness + "x · " + liningLabel + "\n" +
          "• Fabric: " + supplyLabel + " (~" + mainFabricMetres.toFixed(1) + "m)\n"
        : "• Quantity: " + qty + " item(s) for Tue/Fri batch slot\n") +
      "• Area / Route: " + routeLabel + "\n" +
      "• Website Planning Range: " + formatZAR(lowEst) + " – " + formatZAR(highEst);

    if (outWaBtn) {
      outWaBtn.href =
        "https://wa.me/" + WA_NUMBER + "?text=" + encodeURIComponent(latestSpecSummary);
    }
  }

  [
    estProject,
    estWidth,
    estDrop,
    estQty,
    estFullness,
    estLining,
    estSupply,
    estRoute,
    estCustomKm,
  ].forEach((el) => {
    if (el) {
      el.addEventListener("input", updateEstimator);
      el.addEventListener("change", updateEstimator);
    }
  });

  if (outCopyBtn) {
    outCopyBtn.addEventListener("click", () => {
      if (!latestSpecSummary) return;
      if (navigator.clipboard && navigator.clipboard.writeText) {
        navigator.clipboard.writeText(latestSpecSummary).then(() => {
          showToast("Specification copied — paste into WhatsApp or email!");
        });
      }
    });
  }

  updateEstimator();

  // 5. Owner Hub links: only shown when the private preview server is running (not on public hosting)
  if (location.protocol.indexOf("http") === 0 && !/github\.io$/.test(location.hostname)) {
    fetch("/hub/", { cache: "no-store" })
      .then((res) => {
        if (res.ok) {
          document.querySelectorAll(".js-hub-link").forEach((el) => el.removeAttribute("hidden"));
        }
      })
      .catch(() => {});
  }

  // 4. Digital Kit 4-Page Visual Preview Switcher
  const kitMainImg = document.getElementById("kit-main-img");
  const kitMainCaption = document.getElementById("kit-main-caption");
  const kitThumbs = document.querySelectorAll(".js-kit-thumb");

  kitThumbs.forEach((btn) => {
    btn.addEventListener("click", () => {
      kitThumbs.forEach((b) => b.classList.remove("active"));
      btn.classList.add("active");
      if (kitMainImg) {
        kitMainImg.src = btn.dataset.src;
        kitMainImg.alt = btn.dataset.caption;
      }
      if (kitMainCaption) {
        kitMainCaption.textContent = btn.dataset.caption;
      }
    });
  });
})();
