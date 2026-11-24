import { Img, staticFile } from "remotion";
import { BilibiliCover } from "../../shared/vertical/BilibiliCover";

/** Bilibili's 16:9 card: the chat with the salary answer, and both of them. */
export const HrBotBilibiliCover: React.FC = () => (
  <BilibiliCover
    frame={
      <Img
        src={staticFile("vr72/cover.png")}
        style={{ width: 1080, height: 1920 }}
      />
    }
    crop={{ x: 0.05, y: 0.345, w: 0.9, h: 0.43 }}
    zh="公司的HR机器人"
    big="泄露工资"
    zhSub="把经理的工资告诉了实习生"
    en="My HR bot leaked his manager's pay."
  />
);
