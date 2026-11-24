import { Img, staticFile } from "remotion";
import { BilibiliCover } from "../../shared/vertical/BilibiliCover";

/** Bilibili's 16:9 card: DELETE 1000000 on the screen, and both of them. */
export const BannedOrdersBilibiliCover: React.FC = () => (
  <BilibiliCover
    frame={
      <Img
        src={staticFile("vr73/cover.png")}
        style={{ width: 1080, height: 1920 }}
      />
    }
    crop={{ x: 0.05, y: 0.43, w: 0.9, h: 0.43 }}
    zh="删12个用户的订单"
    big="全删了"
    zhSub="子查询借了外层的列"
    en="12 users' orders. It deleted all 1,000,000."
  />
);
