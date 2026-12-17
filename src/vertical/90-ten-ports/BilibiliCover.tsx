import { Img, staticFile } from "remotion";
import { BilibiliCover } from "../../shared/vertical/BilibiliCover";
import { PORTS, Sign } from "./Reel";

/** The reel's last frame: the whole building, every sign lettered. */
const Building: React.FC = () => (
  <div style={{ position: "absolute", inset: 0, width: 1080, height: 1920 }}>
    <Img
      src={staticFile("vr90/cover-frame.jpg")}
      style={{ position: "absolute", left: 0, top: 0, width: 1080 }}
    />
    {PORTS.map((p, i) => (
      <Sign key={p} i={i} frame={389} t={99} />
    ))}
  </div>
);

/** Bilibili's 16:9 card: the building with all ten ports, and the claim. */
export const TenPortsBilibiliCover: React.FC = () => (
  <BilibiliCover
    frame={<Building />}
    crop={{ x: 0.0, y: 0.215, w: 1.0, h: 0.52 }}
    zh="开发者必知"
    big="10 个端口"
    zhSub="每个端口一个程序"
    en="10 ports every developer should know."
  />
);
