import { BilibiliCover } from "../../shared/vertical/BilibiliCover";
import { AgentWipeCover } from "./Cover";

/** Bilibili's 16:9 card: the emptied box, the full bin, and the time it took. */
export const AgentWipeBilibiliCover: React.FC = () => (
  <BilibiliCover
    frame={<AgentWipeCover />}
    crop={{ x: 0.0, y: 0.36, w: 1.0, h: 0.42 }}
    zh="AI 代理清空了生产库"
    big="2 毫秒"
    zhSub="二十万订单没了"
    en="The AI agent wiped production in 2 ms."
  />
);
