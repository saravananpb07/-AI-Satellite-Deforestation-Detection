"""Siamese U-Net for Sentinel-2 forest-loss change detection."""

import torch
from torch import nn
from torch.nn import functional as F


class ConvBlock(nn.Module):
    def __init__(self, in_channels: int, out_channels: int):
        super().__init__()
        self.layers = nn.Sequential(
            nn.Conv2d(in_channels, out_channels, kernel_size=3, padding=1, bias=False),
            nn.GroupNorm(8, out_channels),
            nn.ReLU(inplace=True),
            nn.Conv2d(out_channels, out_channels, kernel_size=3, padding=1, bias=False),
            nn.GroupNorm(8, out_channels),
            nn.ReLU(inplace=True),
        )

    def forward(self, inputs: torch.Tensor) -> torch.Tensor:
        return self.layers(inputs)


class TemporalChangeNet(nn.Module):
    """Shared-weight encoder with symmetric temporal-difference skip features."""

    def __init__(self, input_channels: int = 4):
        super().__init__()
        self.encoder0 = ConvBlock(input_channels, 16)
        self.encoder1 = ConvBlock(16, 32)
        self.encoder2 = ConvBlock(32, 64)
        self.encoder3 = ConvBlock(64, 128)
        self.pool = nn.MaxPool2d(2)

        self.decoder2 = ConvBlock(128 + 64, 64)
        self.decoder1 = ConvBlock(64 + 32, 32)
        self.decoder0 = ConvBlock(32 + 16, 16)
        self.head = nn.Conv2d(16, 1, kernel_size=1)

    def _encode(self, image: torch.Tensor) -> tuple[torch.Tensor, ...]:
        level0 = self.encoder0(image)
        level1 = self.encoder1(self.pool(level0))
        level2 = self.encoder2(self.pool(level1))
        level3 = self.encoder3(self.pool(level2))
        return level0, level1, level2, level3

    @staticmethod
    def _difference(
        before: torch.Tensor,
        after: torch.Tensor,
    ) -> torch.Tensor:
        return torch.abs(after - before)

    @staticmethod
    def _upsample(inputs: torch.Tensor, reference: torch.Tensor) -> torch.Tensor:
        return F.interpolate(inputs, size=reference.shape[-2:], mode="bilinear", align_corners=False)

    def forward(self, before: torch.Tensor, after: torch.Tensor) -> torch.Tensor:
        before_features = self._encode(before)
        after_features = self._encode(after)

        level0 = self._difference(before_features[0], after_features[0])
        level1 = self._difference(before_features[1], after_features[1])
        level2 = self._difference(before_features[2], after_features[2])
        level3 = self._difference(before_features[3], after_features[3])

        decoded = self.decoder2(torch.cat((self._upsample(level3, level2), level2), dim=1))
        decoded = self.decoder1(torch.cat((self._upsample(decoded, level1), level1), dim=1))
        decoded = self.decoder0(torch.cat((self._upsample(decoded, level0), level0), dim=1))
        return self.head(decoded)
