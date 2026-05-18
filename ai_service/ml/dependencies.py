def missing_ml_dependencies():
    missing = []
    for module_name, package_name in [
        ('torch', 'torch'),
        ('sklearn', 'scikit-learn'),
        ('matplotlib', 'matplotlib'),
        ('numpy', 'numpy'),
        ('pandas', 'pandas'),
    ]:
        try:
            __import__(module_name)
        except ImportError:
            missing.append(package_name)
    return missing


def dependency_error_payload():
    missing = missing_ml_dependencies()
    return {
        'detail': 'Missing AI/ML dependencies.',
        'missing': missing,
        'install_recommended': 'py -3.12 -m pip install -r requirements-ai.txt',
        'note': 'PyTorch is usually more reliable on Python 3.12 than the current Python 3.14 runtime.',
    }
