import { BilibiliCover } from "../../shared/vertical/BilibiliCover";
import { ListCopyCover } from "./Cover";

/** Bilibili's 16:9 card: the line of code and the cast in the pizzeria. */
export const ListCopyBilibiliCover: React.FC = () => (
  <BilibiliCover
    frame={<ListCopyCover />}
    crop={{ x: 0.0, y: 0.336, w: 1.0, h: 0.445 }}
    zh="这不是拷贝"
    big="b = a"
    zhSub="两个名字，一个列表"
    en="This Python line is not a copy."
  />
);
