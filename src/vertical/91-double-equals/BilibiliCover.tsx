import { BilibiliCover } from "../../shared/vertical/BilibiliCover";
import { DoubleEqualsCover } from "./Cover";

/** Bilibili's 16:9 card: the comparison and the cast at the bench. */
export const DoubleEqualsBilibiliCover: React.FC = () => (
  <BilibiliCover
    frame={<DoubleEqualsCover />}
    crop={{ x: 0.0, y: 0.355, w: 1.0, h: 0.43 }}
    zh="两个等号的坑"
    big={'"" == 0'}
    zhSub="空字符串等于零"
    en="Two equals signs gave away a keyboard."
  />
);
