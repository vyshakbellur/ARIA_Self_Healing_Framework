"""Allowlisted local runtime observations, not authenticated source attribution."""
def runtime_identity(info):
    config = info.get('Config', {})
    labels = config.get('Labels') or {}
    values = {'container_id': info.get('Id'), 'image_id': info.get('Image'),
              'hostname': config.get('Hostname'),
              'service': labels.get('com.docker.compose.service'),
              'project': labels.get('com.docker.compose.project'),
              'started_at': info.get('State', {}).get('StartedAt')}
    if any(not isinstance(v, str) or not v.strip() for v in values.values()):
        raise ValueError('Missing runtime identity')
    if info.get('State', {}).get('Running') is not True:
        raise ValueError('Container not running')
    return values
