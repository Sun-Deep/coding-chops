import { BilibiliCover } from "../../shared/vertical/BilibiliCover";
import { UnionAllCover } from "./Cover";

/** Bilibili's 16:9 card: the result and the cast at the crate. */
export const UnionAllBilibiliCover: React.FC = () => (
  <BilibiliCover
    frame={<UnionAllCover />}
    crop={{ x: 0.0, y: 0.355, w: 1.0, h: 0.43 }}
    zh="UNION 的坑"
    big="8 ≠ 10"
    zhSub="重复的行被删了"
    en="UNION threw away two ice creams."
  />
);
