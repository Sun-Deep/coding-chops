import { BilibiliCover } from "../../shared/vertical/BilibiliCover";
import { OneSpaceCover } from "./Cover";

/** Bilibili's 16:9 card: the command with its stray space, and what it cost. */
export const OneSpaceBilibiliCover: React.FC = () => (
  <BilibiliCover
    frame={<OneSpaceCover />}
    crop={{ x: 0.0, y: 0.4275, w: 1.0, h: 0.353 }}
    zh="多打了一个空格"
    big="812 文件"
    zhSub="rm -rf * .log 全删了"
    en="One space deleted 812 files."
  />
);
