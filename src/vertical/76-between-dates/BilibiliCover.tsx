import { BilibiliCover } from "../../shared/vertical/BilibiliCover";
import { BetweenDatesCover } from "./Cover";

/** Bilibili's 16:9 card: the month's bars with Cyber Monday left out. */
export const BetweenDatesBilibiliCover: React.FC = () => (
  <BilibiliCover
    frame={<BetweenDatesCover />}
    crop={{ x: 0.05, y: 0.34, w: 0.9, h: 0.44 }}
    zh="十一月报表"
    big="$0"
    zhSub="网络星期一没算进去"
    en="Cyber Monday made $0."
  />
);
