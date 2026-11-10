import { Img, staticFile } from "remotion";
import { BilibiliCover } from "../../shared/vertical/BilibiliCover";

/** Bilibili's 16:9 card: the forced update and both of them on the right. */
export const ForcePushBilibiliCover: React.FC = () => (
  <BilibiliCover
    frame={
      <Img
        src={staticFile("vr65/cover.png")}
        style={{ width: 1080, height: 1920 }}
      />
    }
    crop={{ x: 0.05, y: 0.345, w: 0.9, h: 0.43 }}
    zh="强推了 main"
    big="47个提交"
    zhSub="一个不少全找回"
    en="47 commits wiped, all back."
  />
);
