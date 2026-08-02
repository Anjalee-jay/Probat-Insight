import { isUnknownIdentification } from "./Analyzing";

describe("isUnknownIdentification", () => {
  it("returns true for unrecognized stroke messages", () => {
    expect(isUnknownIdentification({ error: "No batting stroke detected" })).toBe(true);
    expect(isUnknownIdentification({ stroke: "unknown" })).toBe(true);
  });

  it("returns false for normal batting analysis results", () => {
    expect(isUnknownIdentification({ success: true, scores: { stance: 82 } })).toBe(false);
  });
});
