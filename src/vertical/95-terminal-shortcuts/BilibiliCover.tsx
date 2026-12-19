import { BilibiliCover } from "../../shared/vertical/BilibiliCover";
import { TerminalShortcutsCover } from "./Cover";

/** Bilibili's 16:9 card: one shortcut to want, and the desk. */
export const TerminalShortcutsBilibiliCover: React.FC = () => (
  <BilibiliCover
    frame={<TerminalShortcutsCover />}
    crop={{ x: 0.0, y: 0.288, w: 1.0, h: 0.49 }}
    zh="终端快捷键"
    big="Ctrl + A"
    zhSub="别再按左箭头了"
    en="10 terminal shortcuts"
  />
);
