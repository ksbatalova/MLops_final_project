from scripts.generate_data import generate_dataset
from scripts.train import encode
def test_reproducibility(): assert generate_dataset(5,7)==generate_dataset(5,7)
def test_feature_ranges():
    for x in generate_dataset(100,9):
        assert 0<=x["feature_usage_ratio"]<=1 and x["plan_type"] in {"basic","standard","premium"}
def test_feature_encoding_length(): assert len(encode(generate_dataset(1)[0]))==9
