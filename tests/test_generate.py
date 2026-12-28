from source_api.generate import write


def test_same_seed_gives_identical_files(tmp_path):
    write(seed=42, out_dir=tmp_path / "first")
    write(seed=42, out_dir=tmp_path / "second")

    files = sorted(path.name for path in (tmp_path / "first").iterdir())
    assert len(files) == 5
    for name in files:
        first = (tmp_path / "first" / name).read_bytes()
        assert first == (tmp_path / "second" / name).read_bytes(), name
