import { BilibiliCover } from "../../shared/vertical/BilibiliCover";
import { EventLoopCover } from "./Cover";

/** Bilibili's 16:9 card: round 1's snippet. */
export const EventLoopBilibiliCover: React.FC = () => (
  <BilibiliCover
    frame={<EventLoopCover />}
    crop={{ x: 0.05, y: 0.39, w: 0.9, h: 0.4 }}
    zh="前端面试"
    big="事件循环"
    zhSub="B 和 C 谁先打印"
    en="What does this print?"
  />
);
