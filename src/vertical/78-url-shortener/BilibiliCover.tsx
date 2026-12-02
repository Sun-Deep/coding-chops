import { BilibiliCover } from "../../shared/vertical/BilibiliCover";
import { UrlShortenerCover } from "./Cover";

/** Bilibili's 16:9 card: the two URLs that clashed. */
export const UrlShortenerBilibiliCover: React.FC = () => (
  <BilibiliCover
    frame={<UrlShortenerCover />}
    crop={{ x: 0.05, y: 0.39, w: 0.9, h: 0.4 }}
    zh="系统设计面试"
    big="短链接"
    zhSub="第27331个就撞了"
    en="Design a URL shortener."
  />
);
