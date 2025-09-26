import os
import pytest
import backend.config as config

def test_config_variables():
    # Предполагается, что .env присутствует и содержит необходимые переменные
    assert config.WORDPRESS_URL is not None and config.WORDPRESS_URL != ""
    assert config.WORDPRESS_USER is not None and config.WORDPRESS_USER != ""
    assert config.WORDPRESS_APP_PASSWORD is not None and config.WORDPRESS_APP_PASSWORD != "" 