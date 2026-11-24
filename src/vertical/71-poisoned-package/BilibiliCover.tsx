import { Img, staticFile } from "remotion";
import { BilibiliCover } from "../../shared/vertical/BilibiliCover";

/** Bilibili's 16:9 card: her installed packages with the one-line file lit, and both of them. */
export const PoisonedPackageBilibiliCover: React.FC = () => (
  <BilibiliCover
    frame={
      <Img
        src={staticFile("vr71/cover.png")}
        style={{ width: 1080, height: 1920 }}
      />
    }
    crop={{ x: 0.05, y: 0.345, w: 0.9, h: 0.43 }}
    zh="微软官方的包在"
    big="偷密钥"
    zhSub="每次启动Python都会发送"
    en="Microsoft's own package stole my keys."
  />
);
