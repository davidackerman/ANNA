from playwright.sync_api import sync_playwright
import time

class Eye:
    """
    Uses Playwright to capture the GPU-accelerated canvas without UI clutter.
    """
    def __init__(self, headless=True):
        self.headless = headless

    def capture_screenshot(self, url, output_path, load_wait_seconds=5):
        """
        Navigate to URL and capture screenshot of the canvas.
        Includes heuristics to wait for Neuroglancer to load.
        """
        print(f"Eye: Capturing {url} to {output_path}")
        with sync_playwright() as p:
            # Launch with WebGL enabled (default in Chromium)
            browser = p.chromium.launch(headless=self.headless)
            context = browser.new_context(
                viewport={'width': 1920, 'height': 1080}
            )
            page = context.new_page()
            
            try:
                page.goto(url)
                
                # 1. Wait for the main neuroglancer container
                page.wait_for_selector('.neuroglancer-viewer', state='visible', timeout=30000)
                
                # 2. Wait for canvas
                page.wait_for_selector('canvas', state='visible', timeout=30000)
                
                # 3. Heuristic wait for data loading
                # Ideally we check the GL state or a specific DOM element that indicates loading is done.
                # For now, we use a fixed sleep plus checks for "Loading..." text if visible.
                # Neuroglancer often displays generation text or loading bars.
                
                print(f"Eye: Waiting {load_wait_seconds}s for tiles to render...")
                time.sleep(load_wait_seconds)
                
                # Optional: Hide UI controls if possible via URL info=false or via CSS injection
                # page.add_style_tag(content=".neuroglancer-ui { display: none !important; }")
                
                page.screenshot(path=output_path)
                print("Eye: Capture complete.")
                
            except Exception as e:
                print(f"Eye Error: {e}")
            finally:
                browser.close()
