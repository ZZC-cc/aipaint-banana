# 图像生成 nano-banana

## OpenAPI Specification

```yaml
openapi: 3.0.1
info:
  title: ''
  description: ''
  version: 1.0.0
paths:
  /v1/images/generations:
    post:
      summary: 图像生成 nano-banana
      deprecated: false
      description: |-
        ### nano-banana (gemini-2.5-flash-image-preview) 支持接口类型

        | 接口类型 | 端点 | 说明 |
        | -------- | ---- | ---- |
        | OpenAI聊天接口 | /v1/chat/completions | 支持流、非流 连续对话 |
        | OpenAI图片生成接口 | /v1/image/generations | 只能文生图 |
        | OpenAI图片编辑接口 | /v1/image/edits | 只能图生图（支持传入1~6张图） |
      tags:
        - 图片生成（image）/Gemini
      parameters: []
      requestBody:
        content:
          application/json:
            schema:
              type: object
              properties:
                prompt:
                  type: string
                  title: 提示词
                  description: 所需图像的文本描述。最大支持输入32,768 Tokens。
                model:
                  type: string
                  title: 模型名称
                  enum:
                    - nano-banana
                    - gemini-2.5-flash-image-preview
                  x-apifox-enum:
                    - value: nano-banana
                      name: ''
                      description: ''
                    - value: gemini-2.5-flash-image-preview
                      name: ''
                      description: ''
                  examples:
                    - gemini-2.5-flash-image-preview
              x-apifox-orders:
                - prompt
                - model
              required:
                - prompt
                - model
            example:
              model: gemini-2.5-flash-image-preview
              prompt: 一张逼真的高分辨率照片，拍摄的是繁忙的城市街道
      responses:
        '200':
          description: ''
          content:
            application/json:
              schema:
                type: object
                properties:
                  created:
                    type: integer
                  data:
                    type: array
                    items:
                      type: object
                      properties:
                        b64_json:
                          type: string
                      x-apifox-orders:
                        - b64_json
                  usage:
                    type: object
                    properties:
                      input_tokens:
                        type: integer
                      input_tokens_details:
                        type: object
                        properties:
                          image_tokens:
                            type: integer
                          text_tokens:
                            type: integer
                        required:
                          - image_tokens
                          - text_tokens
                        x-apifox-orders:
                          - image_tokens
                          - text_tokens
                      output_tokens:
                        type: integer
                      total_tokens:
                        type: integer
                    required:
                      - input_tokens
                      - input_tokens_details
                      - output_tokens
                      - total_tokens
                    x-apifox-orders:
                      - input_tokens
                      - input_tokens_details
                      - output_tokens
                      - total_tokens
                required:
                  - created
                  - data
                  - usage
                x-apifox-orders:
                  - created
                  - data
                  - usage
              example:
                created: 1745984918
                data:
                  - b64_json: iVBORw0KGgoAAAANSUhEUgAABAAAAAYACAI...
                usage:
                  input_tokens: 8
                  input_tokens_details:
                    image_tokens: 0
                    text_tokens: 8
                  output_tokens: 1308
                  total_tokens: 1316
          headers: {}
          x-apifox-name: 成功
      security:
        - bearer: []
      x-apifox-folder: 图片生成（image）/Gemini
      x-apifox-status: released
      x-run-in-apifox: https://app.apifox.com/web/project/5076588/apis/api-345881374-run
components:
  schemas: {}
  securitySchemes:
    bearer:
      type: http
      scheme: bearer
servers:
  - url: https://api.gpt.ge
    description: 线上
security:
  - bearer: []

```
# 图像编辑 nano-banana

## OpenAPI Specification

```yaml
openapi: 3.0.1
info:
  title: ''
  description: ''
  version: 1.0.0
paths:
  /v1/images/edits:
    post:
      summary: 图像编辑 nano-banana
      deprecated: false
      description: |-
        :::tip
        注意：该接口使用FormData参数请求，并非Json格式参数。
        :::

        ### nano-banana (gemini-2.5-flash-image-preview) 支持接口类型

        | 接口类型 | 端点 | 说明 |
        | -------- | ---- | ---- |
        | OpenAI聊天接口 | /v1/chat/completions | 支持流、非流 连续对话 |
        | OpenAI图片生成接口 | /v1/image/generations | 只能文生图 |
        | OpenAI图片编辑接口 | /v1/image/edits | 只能图生图（支持传入1~6张图） |
      tags:
        - 图片生成（image）/Gemini
      parameters: []
      requestBody:
        content:
          multipart/form-data:
            schema:
              type: object
              properties:
                image:
                  description: |-
                    源图像（最多传入6张图）3张以内效果最佳。
                    要编辑的图像 `File` 对象或对象数组，必须是`png`、`jpeg`、`jpg`、`webp` 等格式。
                  example: ''
                  type: string
                  format: binary
                prompt:
                  description: 所需图像的文本描述，最大支持输入32,768 Tokens。
                  example: 使用提供的客厅图片，将蓝色沙发更改为复古棕色真皮切斯特菲尔德沙发...
                  type: string
                model:
                  type: string
                  enum:
                    - nano-banana
                    - gemini-2.5-flash-image-preview
                  x-apifox-enum:
                    - value: nano-banana
                      name: ''
                      description: ''
                    - value: gemini-2.5-flash-image-preview
                      name: ''
                      description: ''
                  description: 模型名称，用于图像生成的模型。
                  example: gemini-2.5-flash-image-preview
              required:
                - image
                - prompt
                - model
            example:
              image: '@otter.png'
              mask: '@mask.png'
              prompt: 一只可爱的海獺宝宝戴着贝雷帽。
              'n': 2
              size: 1024x1024
      responses:
        '200':
          description: ''
          content:
            application/json:
              schema:
                type: object
                properties:
                  created:
                    type: integer
                  data:
                    type: array
                    items:
                      type: object
                      properties:
                        url:
                          type: string
                      x-apifox-orders:
                        - url
                required:
                  - created
                  - data
                x-apifox-orders:
                  - created
                  - data
              example:
                created: 1745984918
                data:
                  - b64_json: iVBORw0KGgoAAAANSUhEUgAABAAAAAYACAI...
                usage:
                  input_tokens: 1298
                  input_tokens_details:
                    image_tokens: 1290
                    text_tokens: 8
                  output_tokens: 1308
                  total_tokens: 1316
          headers: {}
          x-apifox-name: 成功
      security:
        - bearer: []
      x-apifox-folder: 图片生成（image）/Gemini
      x-apifox-status: released
      x-run-in-apifox: https://app.apifox.com/web/project/5076588/apis/api-345967870-run
components:
  schemas: {}
  securitySchemes:
    bearer:
      type: http
      scheme: bearer
servers:
  - url: https://api.gpt.ge
    description: 线上
security:
  - bearer: []

```