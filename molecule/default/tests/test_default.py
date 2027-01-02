import os

import testinfra.utils.ansible_runner

testinfra_hosts = testinfra.utils.ansible_runner.AnsibleRunner(
    os.environ['MOLECULE_INVENTORY_FILE']).get_hosts('all')


def test_hosts_file(host):
    f = host.file('/etc/hosts')

    assert f.exists
    assert f.user == 'root'
    assert f.group == 'root'


def test_minio_binary(host):
    f = host.file('/opt/minio/minio')

    assert f.exists
    assert f.user == 'root'


def test_service_running_and_enabled(host):
    assert not host.ansible(
            "service",
            "name=minio enabled=true state=started")['changed']


def test_service_listens_on_configured_address(host):
    addr = host.ansible("setup")["ansible_facts"]["ansible_default_ipv4"]["address"]
    assert host.socket(f"tcp://{addr}:9091").is_listening
