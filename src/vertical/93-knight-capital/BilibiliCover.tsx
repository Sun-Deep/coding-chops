import { BilibiliCover } from "../../shared/vertical/BilibiliCover";
import { KnightCapitalCover } from "./Cover";

/** Bilibili's 16:9 card: the cost and Pip on the trading floor. */
export const KnightCapitalBilibiliCover: React.FC = () => (
  <BilibiliCover
    frame={<KnightCapitalCover />}
    crop={{ x: 0.0, y: 0.355, w: 1.0, h: 0.43 }}
    zh="45 分钟亏掉"
    big="$4.6 亿"
    zhSub="漏更新了一台服务器"
    en="Knight Capital, 1 August 2012."
  />
);
