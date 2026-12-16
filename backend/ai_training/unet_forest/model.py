"""ResNet34 U-Net for single-image Sentinel-2 forest-cover segmentation."""

from pathlib import Path

import torch
from torch import nn
from torch.nn import functional as F
from torchvision.models import resnet34


WORKSPACE = Path(__file__).resolve().parent
DEFAULT_WEIGHTS = WORKSPACE / "weights" / "resnet34-b627a593.pth"


class DecoderBlock(nn.Module):
    def __init__(self, input_channels: int, output_channels: int):
        super().__init__()
        self.layers = nn.Sequential(
            nn.Conv2d(input_channels, output_channels, kernel_size=3, padding=1, bias=False),
            nn.BatchNorm2d(output_channels),
            nn.ReLU(inplace=True),
            nn.Conv2d(output_channels, output_channels, kernel_size=3, padding=1, bias=False),
            nn.BatchNorm2d(output_channels),
            nn.ReLU(inplace=True),
        )

    def forward(self, inputs: torch.Tensor, skip: torch.Tensor) -> torch.Tensor:
        inputs = F.interpolate(
            inputs,
            size=skip.shape[-2:],
            mode="bilinear",
            align_corners=False,
        )
        return self.layers(torch.cat((inputs, skip), dim=1))


class ResNet34UNet(nn.Module):
    """Binary tree-cover segmentation with a four-band ResNet34 encoder.

    Inputs are float tensors shaped ``(batch, 4, height, width)`` in
    Red/Green/Blue/NIR order. Convert source uint16 DN values to reflectance
    with the raster's 0.0001 scale, apply ImageNet mean/std to RGB, and apply
    the training-split mean/std to NIR before calling the model. Invalid
    pixels should be zeroed after normalization. The output is one logit
    channel; apply sigmoid only when probabilities are needed.

    When pretrained weights are enabled, the original RGB stem filters are
    copied unchanged and the fourth (NIR) filter is initialized to the mean
    of the three RGB filters. No network download is performed here.
    """

    def __init__(
        self,
        pretrained: bool = True,
        weights_path: Path = DEFAULT_WEIGHTS,
    ):
        super().__init__()
        encoder = resnet34(weights=None)

        if pretrained:
            if not weights_path.is_file():
                raise FileNotFoundError(
                    f"Local ResNet34 weights not found: {weights_path}"
                )
            state = torch.load(weights_path, map_location="cpu", weights_only=True)
            encoder.load_state_dict(state, strict=True)

        rgb_stem = encoder.conv1
        four_band_stem = nn.Conv2d(
            4,
            rgb_stem.out_channels,
            kernel_size=rgb_stem.kernel_size,
            stride=rgb_stem.stride,
            padding=rgb_stem.padding,
            bias=False,
        )
        if pretrained:
            with torch.no_grad():
                four_band_stem.weight[:, :3].copy_(rgb_stem.weight)
                four_band_stem.weight[:, 3:4].copy_(
                    rgb_stem.weight.mean(dim=1, keepdim=True)
                )
        encoder.conv1 = four_band_stem
        encoder.fc = nn.Identity()
        self.encoder = encoder

        self.decoder16 = DecoderBlock(512 + 256, 256)
        self.decoder8 = DecoderBlock(256 + 128, 128)
        self.decoder4 = DecoderBlock(128 + 64, 64)
        self.decoder2 = DecoderBlock(64 + 64, 64)
        self.head = nn.Conv2d(64, 1, kernel_size=1)

    def forward(self, inputs: torch.Tensor) -> torch.Tensor:
        if inputs.ndim != 4 or inputs.shape[1] != 4:
            raise ValueError(
                "Expected input shaped (batch, 4, height, width) in RGBNIR order."
            )

        input_size = inputs.shape[-2:]
        x0 = self.encoder.relu(self.encoder.bn1(self.encoder.conv1(inputs)))
        x1 = self.encoder.layer1(self.encoder.maxpool(x0))
        x2 = self.encoder.layer2(x1)
        x3 = self.encoder.layer3(x2)
        x4 = self.encoder.layer4(x3)

        decoded = self.decoder16(x4, x3)
        decoded = self.decoder8(decoded, x2)
        decoded = self.decoder4(decoded, x1)
        decoded = self.decoder2(decoded, x0)
        decoded = F.interpolate(
            decoded,
            size=input_size,
            mode="bilinear",
            align_corners=False,
        )
        return self.head(decoded)
