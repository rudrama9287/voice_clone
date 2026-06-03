import sys
import logging

logger = logging.getLogger(__name__)

def check_models_on_startup():
    """
    Verify that OmniVoice is available.
    OpenVoice is optional during startup.
    """

    logger.info("Running startup model checks...")

    # --------------------------------------------------
    # OmniVoice (Required)
    # --------------------------------------------------
    try:
        from services.tts import is_available as is_omnivoice_available

        if not is_omnivoice_available():
            logger.error("OmniVoice is not installed or unavailable.")
            sys.exit(1)

        logger.info("OmniVoice available.")

    except Exception as e:
        logger.error(f"OmniVoice startup check failed: {e}")
        sys.exit(1)

    # --------------------------------------------------
    # OpenVoice V2 (Optional)
    # --------------------------------------------------
    try:
        from services.voice_conversion import (
            is_available as is_openvoice_available
        )

        if not is_openvoice_available():
            logger.warning(
                "OpenVoice V2 not installed or checkpoints missing."
            )
            logger.warning(
                "Voice-to-Voice features will be disabled."
            )
        else:
            logger.info("OpenVoice V2 available.")

    except Exception as e:
        logger.warning(
            f"OpenVoice V2 check skipped: {e}"
        )
        logger.warning(
            "Voice-to-Voice features will be disabled."
        )

    logger.info("Startup model checks completed.")

# import os
# import sys
# import logging

# logger = logging.getLogger(__name__)

# def check_models_on_startup():
#     """
#     Verify that OmniVoice and OpenVoice dependencies and checkpoints
#     are installed and available before starting the server.
#     """
#     logger.info("Running startup model checks...")
    
#     # Check OmniVoice
#     from services.tts import is_available as is_omnivoice_available
#     if not is_omnivoice_available():
#         logger.error("OmniVoice is not installed or unavailable.")
#         sys.exit(1)
    
#     # Check OpenVoice V2
#     from services.voice_conversion import is_available as is_openvoice_available
#     if not is_openvoice_available():
#         logger.error("OpenVoice V2 is not installed or checkpoints are missing.")
#         logger.error("Run setup.sh or setup.ps1 to download checkpoints.")
#         sys.exit(1)
        
#     logger.info("All model checks passed.")
