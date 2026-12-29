# autogen-ext-dns-aid

DNS-AID agent discovery and publishing as AutoGen tools.

> Microsoft has archived AutoGen and points new projects to
> [Microsoft Agent Framework](https://github.com/microsoft/agent-framework).
> This package works with the last AutoGen release, `autogen-core` 0.7.5.

```python
from autogen_ext_dns_aid import DnsAidDiscoverTool, DnsAidPublishTool

tools = [DnsAidDiscoverTool(), DnsAidPublishTool(backend_name="route53")]
```

Publishing and unpublishing need a DNS backend. Pass `backend_name`, or set
`DNS_AID_BACKEND`. Discovery needs no credentials.
