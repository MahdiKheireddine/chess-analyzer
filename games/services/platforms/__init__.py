"""Stateless verification clients for external chess platforms.

This subpackage is intentionally free of any Django/project imports so it can
be tested (and reused) in isolation. It only answers "does this username exist
on this platform?" and returns the canonical username casing.
"""
