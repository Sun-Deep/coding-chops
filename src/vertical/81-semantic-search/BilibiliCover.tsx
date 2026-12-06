import { BilibiliCover } from "../../shared/vertical/BilibiliCover";
import { SemanticSearchCover } from "./Cover";

/** Bilibili's 16:9 card: the search that found nothing. */
export const SemanticSearchBilibiliCover: React.FC = () => (
  <BilibiliCover
    frame={<SemanticSearchCover />}
    crop={{ x: 0.05, y: 0.38, w: 0.9, h: 0.42 }}
    zh="AI 面试题"
    big="语义搜索"
    zhSub="为什么搜不到"
    en="Fix our search."
  />
);
