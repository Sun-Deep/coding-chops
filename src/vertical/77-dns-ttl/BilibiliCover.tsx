import { BilibiliCover } from "../../shared/vertical/BilibiliCover";
import { DnsTtlCover } from "./Cover";

/** Bilibili's 16:9 card: half the customers failing at the old server. */
export const DnsTtlBilibiliCover: React.FC = () => (
  <BilibiliCover
    frame={<DnsTtlCover />}
    crop={{ x: 0.05, y: 0.36, w: 0.9, h: 0.44 }}
    zh="网站搬家后"
    big="打不开"
    zhSub="DNS 缓存了一整天"
    en="I moved our shop. Half can't reach it."
  />
);
