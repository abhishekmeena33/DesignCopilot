// DesignCopilot - Figma plugin main code
// Parses selection → layout graph, runs local WCAG heuristics, and communicates with UI + backend.

figma.showUI(__html__, { width: 380, height: 520 });

// Build a simplified layout graph from selection
function rgbaToHex(paint) {
  if (!paint || paint.type !== 'SOLID') return null;
  const r = Math.round(paint.color.r * 255);
  const g = Math.round(paint.color.g * 255);
  const b = Math.round(paint.color.b * 255);
  const toHex = (n) => n.toString(16).padStart(2, '0');
  return `#${toHex(r)}${toHex(g)}${toHex(b)}`.toUpperCase();
}

function collect(node) {
  const base = {
    id: node.id,
    name: node.name,
    type: node.type,
    x: node.x, y: node.y, w: node.width, h: node.height,
    fills: [],
    strokes: [],
    fontSize: null,
    characters: null,
    parent: node.parent ? node.parent.id : null
  };
  try {
    if ("fills" in node && Array.isArray(node.fills) && node.fills.length > 0) {
      const hex = rgbaToHex(node.fills[0]);
      if (hex) base.fills.push(hex);
    }
    if ("strokes" in node && Array.isArray(node.strokes) && node.strokes.length > 0) {
      const hex = rgbaToHex(node.strokes[0]);
      if (hex) base.strokes.push(hex);
    }
    if (node.type === "TEXT") {
      // load and read fontSize and contents
      // (font loading omitted for brevity; in production use figma.loadFontAsync)
      if (node.fontSize) base.fontSize = node.fontSize;
      if (node.characters) base.characters = node.characters;
    }
  } catch (e) {}
  return base;
}

function walk(node, out=[]) {
  out.push(collect(node));
  if ("children" in node) {
    for (const c of node.children) walk(c, out);
  }
  return out;
}

function getSelectionGraph() {
  const nodes = [];
  const sel = figma.currentPage.selection;
  if (!sel || sel.length === 0) return nodes;
  for (const item of sel) {
    walk(item, nodes);
  }
  return nodes;
}

// Simple local WCAG-ish checks
function luminance(hex) {
  const c = hex.replace('#','');
  const r = parseInt(c.substr(0,2), 16) / 255;
  const g = parseInt(c.substr(2,2), 16) / 255;
  const b = parseInt(c.substr(4,2), 16) / 255;
  const f = (u) => (u <= 0.03928) ? u/12.92 : Math.pow((u+0.055)/1.055, 2.4);
  return 0.2126*f(r) + 0.7152*f(g) + 0.0722*f(b);
}

function contrastRatio(fg, bg) {
  if (!fg || !bg) return null;
  const L1 = luminance(fg) + 0.05;
  const L2 = luminance(bg) + 0.05;
  return (Math.max(L1,L2) / Math.min(L1,L2)).toFixed(2);
}

function localChecks(graph) {
  const issues = [];
  for (const n of graph) {
    if (n.type === "TEXT") {
      // Contrast against nearest background (naively parent fill or white)
      const fg = n.fills && n.fills[0] ? n.fills[0] : "#000000";
      let bg = "#FFFFFF";
      // Find a parent fill if present
      const parent = graph.find(g => g.id === n.parent);
      if (parent && parent.fills && parent.fills[0]) bg = parent.fills[0];
      const cr = contrastRatio(fg, bg);
      if (cr && parseFloat(cr) < 4.5) {
        issues.push({ id: n.id, rule: "contrast", value: cr, message: `Low contrast (${cr}) for text '${n.name}'` });
      }
      // Font size
      if (n.fontSize && n.fontSize < 12) {
        issues.push({ id: n.id, rule: "fontSize", value: n.fontSize, message: `Small font ${n.fontSize}px in '${n.name}'` });
      }
      // Tap target (approx. using text bounds)
      if (n.w < 44 || n.h < 44) {
        issues.push({ id: n.id, rule: "tapTarget", value: `${n.w}x${n.h}`, message: `Tap target below 44x44px in '${n.name}'` });
      }
    }
    // Grid alignment heuristic (snap to 4px)
    const grid = 4;
    if (Math.round(n.x) % grid !== 0 || Math.round(n.y) % grid !== 0) {
      issues.push({ id: n.id, rule: "grid", value: `${Math.round(n.x)},${Math.round(n.y)}`, message: `Off-grid alignment near ${Math.round(n.x)},${Math.round(n.y)}` });
    }
  }
  return issues;
}

// Receive UI requests
figma.ui.onmessage = async (msg) => {
  if (msg.type === 'scan') {
    const graph = getSelectionGraph();
    const issues = localChecks(graph);
    figma.ui.postMessage({ type: 'scan-result', graph, issues });
  } else if (msg.type === 'send-to-backend') {
    const graph = getSelectionGraph();
    const res = await fetch(msg.backendUrl || 'http://127.0.0.1:5001/analyze', {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ graph, tokensUrl: msg.tokensUrl || '' })
    }).then(r => r.json()).catch(e => ({ error: String(e) }));
    figma.ui.postMessage({ type: 'backend-result', payload: res });
  } else if (msg.type === 'apply-fix') {
    // demo: if text node, increase font size to token scale[2]
    const { nodeId, fontSize } = msg;
    const node = figma.getNodeById(nodeId);
    if (node && node.type === 'TEXT') {
      try {
        await figma.loadFontAsync(node.fontName);
      } catch (e) {}
      try {
        node.fontSize = fontSize || 14;
      } catch (e) {}
    }
  }
};
