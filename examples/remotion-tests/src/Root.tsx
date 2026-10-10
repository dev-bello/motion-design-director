import { Composition } from "remotion";
import { HandoffZoom } from "./HandoffZoom";
import { BlurSwap } from "./BlurSwap";
import { ProductWipe } from "./ProductWipe";
import { Showcase } from "./Showcase";
import { FlipPay, WordBuild, SlotPill, TrustMoment, Material, Triplet } from "./Demos";

// Test renders for principles P-012/P-013 (hand-off zoom), P-004 (blur-masked swap),
// P-009 (product-as-wipe). Original placeholder designs, not copies of any reference.
export const Root: React.FC = () => (
  <>
    <Composition id="HandoffZoom-easeIn" component={HandoffZoom} durationInFrames={75} fps={30} width={1080} height={1080} defaultProps={{ variant: "easeIn" as const }} />
    <Composition id="HandoffZoom-easeOut" component={HandoffZoom} durationInFrames={75} fps={30} width={1080} height={1080} defaultProps={{ variant: "easeOut" as const }} />
    <Composition id="BlurSwap" component={BlurSwap} durationInFrames={70} fps={60} width={1080} height={1080} />
    <Composition id="ProductWipe" component={ProductWipe} durationInFrames={110} fps={60} width={1080} height={1080} />
    <Composition id="Showcase" component={Showcase} durationInFrames={75} fps={30} width={1128} height={760} />
    <Composition id="FlipPay" component={FlipPay} durationInFrames={84} fps={30} width={1080} height={1080} />
    <Composition id="WordBuild" component={WordBuild} durationInFrames={60} fps={30} width={1080} height={1080} />
    <Composition id="SlotPill" component={SlotPill} durationInFrames={110} fps={30} width={1080} height={1080} />
    <Composition id="TrustMoment" component={TrustMoment} durationInFrames={130} fps={30} width={1080} height={1080} />
    <Composition id="Material" component={Material} durationInFrames={120} fps={30} width={1080} height={1080} />
    <Composition id="Triplet" component={Triplet} durationInFrames={84} fps={30} width={1080} height={1080} />
  </>
);
