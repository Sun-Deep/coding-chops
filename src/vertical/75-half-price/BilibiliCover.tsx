import { Img, staticFile } from "remotion";
import { BilibiliCover } from "../../shared/vertical/BilibiliCover";

/** Bilibili's 16:9 card: UPDATE 2250 on the tablet, and both of them. */
export const HalfPriceBilibiliCover: React.FC = () => (
  <BilibiliCover
    frame={<Img src={staticFile("vr75/cover.png")} style={{ width: 1080, height: 1920 }} />}
    crop={{ x: 0.05, y: 0.42, w: 0.9, h: 0.47 }}
    zh="只想打折耐克"
    big="全店半价"
    zhSub="AND 先于 OR"
    en="Every shoe went half price."
  />
);
