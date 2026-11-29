def deep_research_skill(topic, focus=None):
    """
    Execute deep internet research on a given topic.
    
    Args:
        topic (str): The exact topic, technology, or comparison to research deeply
        focus (str, optional): Specific focus (e.g. 'benchmarks', 'security vulnerabilities', 'migration path')
    
    Returns:
        dict: Research results with synthesized information
    """
    # This is the main research function
    from tools import deep_research
    result = deep_research(topic=topic, focus=focus)
    return result