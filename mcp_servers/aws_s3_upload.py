#!/usr/bin/env python3
"""
AWS S3 Upload MCP Server
Handles file uploads to AWS S3 and generates shareable links
"""

import asyncio
import json
import os
import sys
from pathlib import Path
from typing import Any, Dict, List, Optional
import boto3
from botocore.exceptions import ClientError, NoCredentialsError
import hashlib
import mimetypes
from datetime import datetime, timedelta

# Add parent directory to path for imports
sys.path.insert(0, str(Path(__file__).parent.parent))

class AWSS3UploadServer:
    """MCP Server for AWS S3 file uploads and link generation"""
    
    def __init__(self):
        self.s3_client = None
        self.bucket_name = None
        self.region = None
        self._initialize_s3_client()
    
    def _initialize_s3_client(self):
        """Initialize S3 client with credentials"""
        try:
            # Get AWS credentials from environment
            aws_access_key = os.getenv('AWS_ACCESS_KEY_ID')
            aws_secret_key = os.getenv('AWS_SECRET_ACCESS_KEY')
            self.region = os.getenv('AWS_DEFAULT_REGION', 'us-east-1')
            
            if not aws_access_key or not aws_secret_key:
                print("⚠️ AWS credentials not found. Please set AWS_ACCESS_KEY_ID and AWS_SECRET_ACCESS_KEY")
                return
            
            # Initialize S3 client
            self.s3_client = boto3.client(
                's3',
                aws_access_key_id=aws_access_key,
                aws_secret_access_key=aws_secret_key,
                region_name=self.region
            )
            
            # Set default bucket name
            self.bucket_name = os.getenv('AWS_S3_BUCKET', 's17class2-reports')
            
            print(f"✅ AWS S3 client initialized for region: {self.region}")
            
        except Exception as e:
            print(f"❌ Failed to initialize S3 client: {e}")
    
    def create_bucket_if_not_exists(self, bucket_name: str) -> Dict[str, Any]:
        """Create S3 bucket if it doesn't exist"""
        try:
            if not self.s3_client:
                return {"success": False, "error": "S3 client not initialized"}
            
            # Check if bucket exists
            try:
                self.s3_client.head_bucket(Bucket=bucket_name)
                return {"success": True, "message": f"Bucket {bucket_name} already exists"}
            except ClientError as e:
                if e.response['Error']['Code'] == '404':
                    # Bucket doesn't exist, create it
                    self.s3_client.create_bucket(
                        Bucket=bucket_name,
                        CreateBucketConfiguration={'LocationConstraint': self.region}
                    )
                    return {"success": True, "message": f"Created bucket {bucket_name}"}
                else:
                    return {"success": False, "error": str(e)}
                    
        except Exception as e:
            return {"success": False, "error": str(e)}
    
    def upload_file_to_s3(self, file_path: str, s3_key: str = None) -> Dict[str, Any]:
        """Upload a file to S3 and return the URL"""
        try:
            if not self.s3_client:
                return {"success": False, "error": "S3 client not initialized"}
            
            # Ensure bucket exists
            bucket_result = self.create_bucket_if_not_exists(self.bucket_name)
            if not bucket_result["success"]:
                return bucket_result
            
            # Check if file exists
            if not os.path.exists(file_path):
                return {"success": False, "error": f"File not found: {file_path}"}
            
            # Generate S3 key if not provided
            if not s3_key:
                file_name = os.path.basename(file_path)
                timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
                s3_key = f"reports/{timestamp}_{file_name}"
            
            # Determine content type
            content_type, _ = mimetypes.guess_type(file_path)
            if not content_type:
                content_type = 'application/octet-stream'
            
            # Upload file
            self.s3_client.upload_file(
                file_path,
                self.bucket_name,
                s3_key,
                ExtraArgs={
                    'ContentType': content_type,
                    'ACL': 'public-read'  # Make file publicly accessible
                }
            )
            
            # Generate URL
            url = f"https://{self.bucket_name}.s3.{self.region}.amazonaws.com/{s3_key}"
            
            return {
                "success": True,
                "url": url,
                "s3_key": s3_key,
                "bucket": self.bucket_name,
                "file_size": os.path.getsize(file_path)
            }
            
        except Exception as e:
            return {"success": False, "error": str(e)}
    
    def upload_directory_to_s3(self, directory_path: str, prefix: str = "reports") -> Dict[str, Any]:
        """Upload all files in a directory to S3"""
        try:
            if not self.s3_client:
                return {"success": False, "error": "S3 client not initialized"}
            
            if not os.path.exists(directory_path):
                return {"success": False, "error": f"Directory not found: {directory_path}"}
            
            uploaded_files = []
            failed_files = []
            
            # Walk through directory
            for root, dirs, files in os.walk(directory_path):
                for file in files:
                    file_path = os.path.join(root, file)
                    relative_path = os.path.relpath(file_path, directory_path)
                    s3_key = f"{prefix}/{relative_path}"
                    
                    result = self.upload_file_to_s3(file_path, s3_key)
                    if result["success"]:
                        uploaded_files.append({
                            "file": relative_path,
                            "url": result["url"],
                            "s3_key": result["s3_key"]
                        })
                    else:
                        failed_files.append({
                            "file": relative_path,
                            "error": result["error"]
                        })
            
            return {
                "success": True,
                "uploaded_files": uploaded_files,
                "failed_files": failed_files,
                "total_uploaded": len(uploaded_files),
                "total_failed": len(failed_files)
            }
            
        except Exception as e:
            return {"success": False, "error": str(e)}
    
    def generate_presigned_url(self, s3_key: str, expiration_hours: int = 24) -> Dict[str, Any]:
        """Generate a presigned URL for temporary access"""
        try:
            if not self.s3_client:
                return {"success": False, "error": "S3 client not initialized"}
            
            expiration = timedelta(hours=expiration_hours)
            presigned_url = self.s3_client.generate_presigned_url(
                'get_object',
                Params={'Bucket': self.bucket_name, 'Key': s3_key},
                ExpiresIn=int(expiration.total_seconds())
            )
            
            return {
                "success": True,
                "presigned_url": presigned_url,
                "expires_in_hours": expiration_hours
            }
            
        except Exception as e:
            return {"success": False, "error": str(e)}
    
    def list_bucket_files(self, prefix: str = "") -> Dict[str, Any]:
        """List all files in the S3 bucket"""
        try:
            if not self.s3_client:
                return {"success": False, "error": "S3 client not initialized"}
            
            response = self.s3_client.list_objects_v2(
                Bucket=self.bucket_name,
                Prefix=prefix
            )
            
            files = []
            if 'Contents' in response:
                for obj in response['Contents']:
                    files.append({
                        "key": obj['Key'],
                        "size": obj['Size'],
                        "last_modified": obj['LastModified'].isoformat(),
                        "url": f"https://{self.bucket_name}.s3.{self.region}.amazonaws.com/{obj['Key']}"
                    })
            
            return {
                "success": True,
                "files": files,
                "total_files": len(files)
            }
            
        except Exception as e:
            return {"success": False, "error": str(e)}

# MCP Server Protocol Implementation
class MCPServer:
    def __init__(self):
        self.s3_server = AWSS3UploadServer()
        self.tools = {
            "upload_file": {
                "description": "Upload a single file to AWS S3",
                "inputSchema": {
                    "type": "object",
                    "properties": {
                        "file_path": {"type": "string", "description": "Path to the file to upload"},
                        "s3_key": {"type": "string", "description": "Optional S3 key for the file"}
                    },
                    "required": ["file_path"]
                }
            },
            "upload_directory": {
                "description": "Upload all files in a directory to AWS S3",
                "inputSchema": {
                    "type": "object",
                    "properties": {
                        "directory_path": {"type": "string", "description": "Path to the directory to upload"},
                        "prefix": {"type": "string", "description": "Optional prefix for S3 keys"}
                    },
                    "required": ["directory_path"]
                }
            },
            "list_files": {
                "description": "List all files in the S3 bucket",
                "inputSchema": {
                    "type": "object",
                    "properties": {
                        "prefix": {"type": "string", "description": "Optional prefix to filter files"}
                    }
                }
            },
            "generate_presigned_url": {
                "description": "Generate a presigned URL for temporary file access",
                "inputSchema": {
                    "type": "object",
                    "properties": {
                        "s3_key": {"type": "string", "description": "S3 key of the file"},
                        "expiration_hours": {"type": "integer", "description": "Hours until URL expires"}
                    },
                    "required": ["s3_key"]
                }
            }
        }
    
    async def handle_request(self, request: Dict[str, Any]) -> Dict[str, Any]:
        """Handle MCP requests"""
        method = request.get("method")
        params = request.get("params", {})
        
        if method == "tools/list":
            return {
                "jsonrpc": "2.0",
                "id": request.get("id"),
                "result": {
                    "tools": [
                        {
                            "name": name,
                            "description": tool["description"],
                            "inputSchema": tool["inputSchema"]
                        }
                        for name, tool in self.tools.items()
                    ]
                }
            }
        
        elif method == "tools/call":
            tool_name = params.get("name")
            arguments = params.get("arguments", {})
            
            if tool_name == "upload_file":
                result = self.s3_server.upload_file_to_s3(
                    arguments.get("file_path"),
                    arguments.get("s3_key")
                )
            elif tool_name == "upload_directory":
                result = self.s3_server.upload_directory_to_s3(
                    arguments.get("directory_path"),
                    arguments.get("prefix", "reports")
                )
            elif tool_name == "list_files":
                result = self.s3_server.list_bucket_files(
                    arguments.get("prefix", "")
                )
            elif tool_name == "generate_presigned_url":
                result = self.s3_server.generate_presigned_url(
                    arguments.get("s3_key"),
                    arguments.get("expiration_hours", 24)
                )
            else:
                result = {"success": False, "error": f"Unknown tool: {tool_name}"}
            
            return {
                "jsonrpc": "2.0",
                "id": request.get("id"),
                "result": {
                    "content": [
                        {
                            "type": "text",
                            "text": json.dumps(result, indent=2)
                        }
                    ]
                }
            }
        
        else:
            return {
                "jsonrpc": "2.0",
                "id": request.get("id"),
                "error": {
                    "code": -32601,
                    "message": f"Method not found: {method}"
                }
            }

async def main():
    """Main function for MCP server"""
    server = MCPServer()
    
    # Read from stdin, write to stdout
    while True:
        try:
            line = await asyncio.get_event_loop().run_in_executor(None, sys.stdin.readline)
            if not line:
                break
            
            request = json.loads(line)
            response = await server.handle_request(request)
            
            print(json.dumps(response))
            sys.stdout.flush()
            
        except Exception as e:
            error_response = {
                "jsonrpc": "2.0",
                "id": None,
                "error": {
                    "code": -32603,
                    "message": f"Internal error: {str(e)}"
                }
            }
            print(json.dumps(error_response))
            sys.stdout.flush()

if __name__ == "__main__":
    asyncio.run(main()) 