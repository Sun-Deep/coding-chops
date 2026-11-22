import { Img, staticFile } from "remotion";
import { BilibiliCover } from "../../shared/vertical/BilibiliCover";

/** Bilibili's 16:9 card: her editor with the password in it, and both of them. */
export const LeakedPasswordBilibiliCover: React.FC = () => (
  <BilibiliCover
    frame={
      <Img
        src={staticFile("vr70/cover.png")}
        style={{ width: 1080, height: 1920 }}
      />
    }
    crop={{ x: 0.05, y: 0.345, w: 0.9, h: 0.43 }}
    zh="我删了密码"
    big="Git还留着"
    zhSub="旧提交里一直都在"
    en="Deleted the password. Git still has it."
  />
);
