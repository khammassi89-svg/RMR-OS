import { loadFont } from "@remotion/fonts";
import { staticFile } from "remotion";

// Arabic fonts, bundled in public/fonts (SIL Open Font Licence): Cairo for captions, Lalezar for titles.
loadFont({ family: "Cairo", url: staticFile("fonts/Cairo-Bold-arabic.woff2"), weight: "700" });
loadFont({ family: "Lalezar", url: staticFile("fonts/Lalezar-arabic.woff2"), weight: "400" });
