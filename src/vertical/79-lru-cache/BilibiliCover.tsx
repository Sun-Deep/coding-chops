import { BilibiliCover } from "../../shared/vertical/BilibiliCover";
import { LruCacheCover } from "./Cover";

/** Bilibili's 16:9 card: the failing test. */
export const LruCacheBilibiliCover: React.FC = () => (
  <BilibiliCover
    frame={<LruCacheCover />}
    crop={{ x: 0.05, y: 0.36, w: 0.9, h: 0.42 }}
    zh="编程面试"
    big="LRU 缓存"
    zhSub="get(1) 为什么是 -1"
    en="Build an LRU cache."
  />
);
