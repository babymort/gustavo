/* Réveil de Gustav0 : le 0 dort, ouvre les yeux quand la voix est prête, dit son nom, puis ses yeux deviennent les deux points de l'heure. */
const NOM = '<path transform="translate(0 94.35) scale(0.06340)" d="M769.0 26.0Q624.0 26.0 498.5 -30.5Q373.0 -87.0 279.5 -187.5Q186.0 -288.0 133.0 -419.5Q80.0 -551.0 80.0 -701.0Q80.0 -856.0 135.5 -988.0Q191.0 -1120.0 287.5 -1218.0Q384.0 -1316.0 508.5 -1370.5Q633.0 -1425.0 772.0 -1425.0Q930.0 -1425.0 1073.0 -1351.0Q1216.0 -1277.0 1319.0 -1137.0L1169.0 -1056.0Q1092.0 -1154.0 986.5 -1206.0Q881.0 -1258.0 770.0 -1258.0Q664.0 -1258.0 569.5 -1215.0Q475.0 -1172.0 402.5 -1095.0Q330.0 -1018.0 289.0 -917.0Q248.0 -816.0 248.0 -698.0Q248.0 -583.0 289.0 -482.0Q330.0 -381.0 401.5 -304.5Q473.0 -228.0 568.0 -185.0Q663.0 -142.0 771.0 -142.0Q857.0 -142.0 934.5 -171.0Q1012.0 -200.0 1077.5 -253.0Q1143.0 -306.0 1189.5 -378.0Q1236.0 -450.0 1260.0 -536.0H915.0V-686.0H1456.0Q1455.0 -539.0 1400.5 -410.0Q1346.0 -281.0 1251.5 -183.0Q1157.0 -85.0 1033.5 -29.5Q910.0 26.0 769.0 26.0ZM1622.0 -380.0V-1000.0H1790.0V-417.0Q1790.0 -341.0 1827.0 -279.0Q1864.0 -217.0 1926.5 -180.5Q1989.0 -144.0 2064.0 -144.0Q2140.0 -144.0 2201.5 -180.5Q2263.0 -217.0 2300.0 -279.0Q2337.0 -341.0 2337.0 -417.0V-1000.0H2505.0L2506.0 0.0H2338.0L2337.0 -127.0Q2284.0 -57.0 2203.0 -15.5Q2122.0 26.0 2028.0 26.0Q1916.0 26.0 1823.5 -28.5Q1731.0 -83.0 1676.5 -175.0Q1622.0 -267.0 1622.0 -380.0ZM3017.0 19.0Q2936.0 16.0 2859.5 -11.5Q2783.0 -39.0 2725.5 -86.5Q2668.0 -134.0 2642.0 -196.0L2786.0 -258.0Q2801.0 -224.0 2840.0 -194.0Q2879.0 -164.0 2930.0 -146.0Q2981.0 -128.0 3033.0 -128.0Q3088.0 -128.0 3136.0 -145.0Q3184.0 -162.0 3214.5 -195.5Q3245.0 -229.0 3245.0 -276.0Q3245.0 -326.0 3211.5 -354.5Q3178.0 -383.0 3127.5 -399.5Q3077.0 -416.0 3025.0 -431.0Q2922.0 -457.0 2841.0 -493.5Q2760.0 -530.0 2713.5 -586.5Q2667.0 -643.0 2667.0 -731.0Q2667.0 -824.0 2718.5 -892.0Q2770.0 -960.0 2854.0 -997.0Q2938.0 -1034.0 3034.0 -1034.0Q3155.0 -1034.0 3255.0 -982.0Q3355.0 -930.0 3404.0 -841.0L3269.0 -762.0Q3252.0 -798.0 3217.0 -825.5Q3182.0 -853.0 3137.0 -869.0Q3092.0 -885.0 3045.0 -886.0Q2987.0 -888.0 2936.5 -871.0Q2886.0 -854.0 2855.5 -819.5Q2825.0 -785.0 2825.0 -734.0Q2825.0 -684.0 2857.5 -658.0Q2890.0 -632.0 2942.5 -616.5Q2995.0 -601.0 3057.0 -581.0Q3148.0 -552.0 3227.0 -514.0Q3306.0 -476.0 3354.5 -419.0Q3403.0 -362.0 3402.0 -278.0Q3402.0 -186.0 3347.0 -117.5Q3292.0 -49.0 3204.5 -13.0Q3117.0 23.0 3017.0 19.0ZM4098.0 -832.0H3871.0L3870.0 0.0H3702.0L3703.0 -832.0H3531.0V-1000.0H3703.0L3702.0 -1314.0H3870.0L3871.0 -1000.0H4098.0ZM5087.0 -1000.0H5255.0V0.0H5087.0L5080.0 -169.0Q5033.0 -82.0 4950.5 -28.0Q4868.0 26.0 4754.0 26.0Q4644.0 26.0 4548.0 -15.5Q4452.0 -57.0 4378.5 -130.5Q4305.0 -204.0 4264.0 -300.0Q4223.0 -396.0 4223.0 -507.0Q4223.0 -614.0 4263.0 -709.0Q4303.0 -804.0 4374.5 -875.5Q4446.0 -947.0 4540.0 -987.5Q4634.0 -1028.0 4742.0 -1028.0Q4860.0 -1028.0 4949.0 -972.5Q5038.0 -917.0 5093.0 -829.0ZM4751.0 -137.0Q4850.0 -137.0 4922.5 -185.5Q4995.0 -234.0 5034.5 -317.0Q5074.0 -400.0 5074.0 -500.0Q5074.0 -602.0 5034.0 -684.5Q4994.0 -767.0 4921.5 -815.5Q4849.0 -864.0 4751.0 -864.0Q4652.0 -864.0 4571.0 -815.0Q4490.0 -766.0 4442.5 -683.5Q4395.0 -601.0 4395.0 -500.0Q4395.0 -399.0 4444.0 -316.5Q4493.0 -234.0 4574.0 -185.5Q4655.0 -137.0 4751.0 -137.0ZM5981.0 0.0H5766.0L5401.0 -1002.0H5580.0L5873.0 -195.0L6166.0 -1002.0H6345.0Z"/>';
function dormir(boite) {
  const e = boite.appendChild(document.createElement("div")); e.id = "reveil";
  e.innerHTML = `<svg viewBox="-4 -4 489.1 108" role="img" aria-label="Gustav0"><g class="lettres">${NOM}</g><g class="zero"><g class="rond">${ZERO}</g><g class="oeil1">${YEUX[0]}</g><g class="oeil2">${YEUX[1]}</g></g></svg>`;
  const $ = s => e.querySelector(s), C = "cubic-bezier(.2,.8,.2,1)", pause = ms => new Promise(r => setTimeout(r, ms));
  const jouer = (x, k, ms, plus) => x.animate(k, { duration: ms, easing: C, fill: "forwards", ...plus }).finished;
  const yeux = [$(".oeil1"), $(".oeil2")], centre = "translate(158.1px,-32px) scale(1.65)", place = "translate(397.11px,0px) scale(1)";
  $(".zero").style.transform = centre;
  jouer($(".zero"), [{ opacity: 0 }, { opacity: 1 }], 700);
  return {
    async reveiller(cadran) {
      const calme = matchMedia("(prefers-reduced-motion: reduce)").matches;
      if (!calme) {
        await pause(300);
        await Promise.all(yeux.map(o => jouer(o, [{ transform: "scaleY(.2)" }, { transform: "scaleY(1)", offset: .3 }, { transform: "scaleY(1)", offset: .55 }, { transform: "scaleY(.1)", offset: .63 }, { transform: "scaleY(1)", offset: .72 }, { transform: "scaleY(.1)", offset: .82 }, { transform: "scaleY(1)" }], 1500)));
        jouer($(".zero"), [{ transform: centre }, { transform: place }], 700);
        await jouer($(".lettres"), [{ opacity: 0, transform: "translateX(24px)" }, { opacity: 1, transform: "none" }], 700, { delay: 150 });
        await pause(1300);
        jouer($(".lettres"), [{ opacity: 1 }, { opacity: 0 }], 350); jouer($(".rond"), [{ opacity: 1 }, { opacity: 0 }], 350);
        if (cadran && cadran.points) {
          const bouts = yeux.map((o, i) => {
            const a = o.getBoundingClientRect(), b = cadran.points[i].getBoundingClientRect(), p = e.appendChild(document.createElement("i"));
            const cote = r => ({ left: r.x + "px", top: r.y + "px", width: r.width + "px", height: r.height + "px" });
            o.style.visibility = "hidden"; cadran.points[i].style.visibility = "hidden"; Object.assign(p.style, cote(a));
            return jouer(p, [cote(a), cote(b)], 800);
          });
          await pause(350); document.body.classList.remove("endormi"); await Promise.all(bouts);
          cadran.points.forEach(p => { p.style.visibility = ""; });
        } else await Promise.all(yeux.map(o => jouer(o, [{ opacity: 1 }, { opacity: 0 }], 350)));
      }
      document.body.classList.remove("endormi"); e.remove();
    },
  };
}
