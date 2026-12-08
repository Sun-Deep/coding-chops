import { BilibiliCover } from "../../shared/vertical/BilibiliCover";
import { JoinOrCover } from "./Cover";

/** Bilibili's 16:9 card: the two of them and the time the OR cost. */
export const JoinOrBilibiliCover: React.FC = () => (
  <BilibiliCover
    frame={<JoinOrCover />}
    crop={{ x: 0.0, y: 0.36, w: 1.0, h: 0.42 }}
    zh="JOIN 里一个 OR"
    big="6分22秒"
    zhSub="改写后 40.5 毫秒"
    en="One OR in a JOIN: 10 billion checks."
  />
);
