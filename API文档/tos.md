# 使用此指令前，请确保安装必要的Python库，例如使用以下命令安装：
# pip install tos

import os
import tos


def upload_file_to_tos(access_key, secret_key, endpoint, region, bucket_name, object_key, file_path):
    """
    title: 上传文件到火山引擎对象存储TOS
    description: 将本地文件上传到火山引擎对象存储TOS服务，支持自定义访问凭证、区域和存储桶信息。
    inputs: 
        - access_key (str): TOS访问密钥ID，eg: "AKTP8pPiLOQU1234abcd"
        - secret_key (str): TOS访问密钥Secret，eg: "ABCDEfghi1234jklmn5678opqrst"
        - endpoint (str): TOS服务端点，eg: "tos-cn-beijing.volces.com"
        - region (str): TOS区域，eg: "cn-beijing"
        - bucket_name (str): 存储桶名称，eg: "my-bucket"
        - object_key (str): 对象键名(存储路径)，eg: "folder/myfile.txt"
        - file_path (str): 要上传的本地文件，eg: "C:/Users/username/Documents/test.txt"
    outputs: 
        - result (str): 上传结果信息，eg: "文件上传成功：test.txt -> my-bucket/folder/myfile.txt"
    """
    
    try:
        # 创建TOS客户端
        client = tos.TosClientV2(access_key, secret_key, endpoint, region)
        
        # 检查文件是否存在
        if not os.path.exists(file_path):
            raise FileNotFoundError(f"文件不存在: {file_path}")
            
        # 上传文件到TOS
        response = client.put_object_from_file(bucket_name, object_key, file_path)
        
        # 构建成功信息
        file_name = os.path.basename(file_path)
        result = f"https://{bucket_name}.{endpoint}/{object_key}"
        return result
        
    except tos.exceptions.TosClientError as e:
        # 客户端异常处理
        error_msg = f"客户端错误: {e.message}, 原因: {e.cause}"
        raise Exception(error_msg)
        
    except tos.exceptions.TosServerError as e:
        # 服务端异常处理
        error_msg = (f"服务端错误: 代码={e.code}, 请求ID={e.request_id}, "
                    f"消息={e.message}, HTTP状态码={e.status_code}")
        raise Exception(error_msg)
        
    except Exception as e:
        # 其他异常处理
        raise Exception(f"上传失败: {str(e)}")
