from chembl_small_molecule_cleaner.main import main


def test_main_runs(capsys):
    main()
    assert "chembl_small_molecule_cleaner" in capsys.readouterr().out
