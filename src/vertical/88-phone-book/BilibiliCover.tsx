import { BilibiliCover } from "../../shared/vertical/BilibiliCover";
import { PhoneBookCover } from "./Cover";

/** Bilibili's 16:9 card: half the phone book going off the counter, and the count. */
export const PhoneBookBilibiliCover: React.FC = () => (
  <BilibiliCover
    frame={<PhoneBookCover />}
    crop={{ x: 0.0, y: 0.36, w: 1.0, h: 0.42 }}
    zh="一百万个名字"
    big="20 次"
    zhSub="二分查找，每次扔掉一半"
    en="1,000,000 names, 20 looks."
  />
);
