import sys

# FIX: Changed import to absolute path starting from 'src'
from src.utils.logger import logger 

class CustomException(Exception):
    """
    Custom exception class designed to give highly descriptive error messages 
    including the file name and line number where the exception occurred.
    """
    def __init__(self, error_message, error_detail:sys):
        """
        Initializes the CustomException.

        Args:
            error_message (str): The primary error message.
            error_detail (sys): The sys module, used to access execution details.
        """
        super().__init__(error_message)
        self.error_message = self.error_message_detail(error_message, error_detail=error_detail)
    
    def error_message_detail(self, error, error_detail:sys):
        """
        Extracts the file name, line number, and error message for detailed logging.
        """
        _,_,exc_tb = error_detail.exc_info()
        file_name = exc_tb.tb_frame.f_code.co_filename
        line_number = exc_tb.tb_lineno
        
        error_message = f"Error occurred in python script name [{file_name}] line number [{line_number}] error message [{str(error)}]"
        
        # Log the detailed error message
        logger.error(error_message)
        
        return error_message
        
    def __str__(self):
        """Returns the full detailed error message."""
        return self.error_message
