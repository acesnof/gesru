from functools import lru_cache
from io import BytesIO
from pathlib import Path

from PIL import Image, ImageChops, ImageOps


MODELO = Path(__file__).parent / 'modelos' / 'u2netp' / 'u2netp.onnx'
LIMITE_LADO = 1600


@lru_cache(maxsize=1)
def _sessao_modelo():
    import onnxruntime

    opcoes = onnxruntime.SessionOptions()
    opcoes.intra_op_num_threads = 2
    opcoes.inter_op_num_threads = 1
    return onnxruntime.InferenceSession(str(MODELO), opcoes, providers=['CPUExecutionProvider'])


def remover_fundo(ficheiro):
    import numpy as np

    with Image.open(ficheiro) as imagem:
        if imagem.width * imagem.height > 16_000_000:
            raise ValueError('A imagem é demasiado grande.')
        original = ImageOps.exif_transpose(imagem).convert('RGBA')
    original.thumbnail((LIMITE_LADO, LIMITE_LADO), Image.Resampling.LANCZOS)
    branco = Image.new('RGB', original.size, 'white')
    imagem_rgb = Image.composite(original.convert('RGB'), branco, original.getchannel('A'))
    amostra = imagem_rgb.resize((320, 320), Image.Resampling.BILINEAR)
    pixels = np.asarray(amostra, dtype=np.float32) / 255
    media = np.array([0.485, 0.456, 0.406], dtype=np.float32)
    desvio = np.array([0.229, 0.224, 0.225], dtype=np.float32)
    entrada = np.ascontiguousarray(((pixels - media) / desvio).transpose(2, 0, 1)[None])
    sessao = _sessao_modelo()
    saida = sessao.run([sessao.get_outputs()[0].name], {sessao.get_inputs()[0].name: entrada})[0][0, 0]
    # Preserva zonas prováveis da pessoa sem recuperar o fundo de confiança baixa.
    opacidade = np.clip((saida - 0.05) / (0.65 - 0.05), 0, 1)
    mascara = Image.fromarray((opacidade * 255).astype(np.uint8))
    mascara = mascara.resize(original.size, Image.Resampling.LANCZOS)
    mascara = ImageChops.multiply(mascara, original.getchannel('A'))
    resultado = Image.composite(original.convert('RGB'), branco, mascara)
    conteudo = BytesIO()
    resultado.save(conteudo, 'PNG')
    return conteudo.getvalue()
