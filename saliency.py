import vertexai
from vertexai.generative_models import GenerativeModel, Part, FinishReason
import vertexai.preview.generative_models as generative_models

class VLMScanner:
    """
    Visual Language Model Scanner.
    Responsible for sending visual feeds to the LLM/VLM for analysis.
    """
    def __init__(self, model_name="gemini-1.5-pro-preview-0409"):
        """
        Initialize the VLM Scanner.
        """
        try:
            # We assume the environment is already authenticated via `gcloud auth application-default login`
            # or GOOGLE_APPLICATION_CREDENTIALS.
            # We don't specify project/location to allow it to pick up defaults from environment.
            vertexai.init() 
            self.model = GenerativeModel(model_name)
            print(f"VLMScanner initialized with model: {model_name}")
            self.enabled = True
        except Exception as e:
            print(f"VLMScanner Warning: Could not initialize Vertex AI ({e}).")
            print("VLM scanning will be SIMULATED (Mock Mode).")
            self.enabled = False

    def scan(self, image_path, prompt="Is there a segmentation error in this image?"):
        """
        Analyze the image using a VLM.
        Returns a dict with 'is_flagged' (bool) and 'reasoning' (str).
        """
        if not self.enabled:
            return {
                "is_flagged": False,
                "reasoning": "VLM SIMULATED: System in Mock Mode (Project ID missing)."
            }

        print(f"VLM: Scanning {image_path} with prompt: '{prompt}'")
        
        try:
            # Load image
            with open(image_path, "rb") as f:
                image_data = f.read()
            
            image_part = Part.from_data(
                mime_type="image/png",
                data=image_data
            )
            
            # Generate content
            # We configure generation for deterministic short answers if possible, 
            # though for reasoning we want some length.
            generation_config = {
                "max_output_tokens": 2048,
                "temperature": 0.4,
                "top_p": 1,
            }
            
            safety_settings = {
                generative_models.HarmCategory.HARM_CATEGORY_HATE_SPEECH: generative_models.HarmBlockThreshold.BLOCK_ONLY_HIGH,
                generative_models.HarmCategory.HARM_CATEGORY_DANGEROUS_CONTENT: generative_models.HarmBlockThreshold.BLOCK_ONLY_HIGH,
                generative_models.HarmCategory.HARM_CATEGORY_SEXUALLY_EXPLICIT: generative_models.HarmBlockThreshold.BLOCK_ONLY_HIGH,
                generative_models.HarmCategory.HARM_CATEGORY_HARASSMENT: generative_models.HarmBlockThreshold.BLOCK_ONLY_HIGH,
            }

            response = self.model.generate_content(
                [image_part, prompt],
                generation_config=generation_config,
                safety_settings=safety_settings,
                stream=False,
            )
            
            text_response = response.text
            
            # Simple heuristic parsing of the response
            # We expect the model (prompted effectively) to mention "Error" or "Flag".
            # For now, we store the full reasoning.
            is_flagged = "yes" in text_response.lower() or "error" in text_response.lower()
            
            return {
                "is_flagged": is_flagged,
                "reasoning": text_response
            }
            
        except Exception as e:
            print(f"VLM Error during scan: {e}")
            return {
                "is_flagged": False,
                "reasoning": f"Error: {e}"
            }

