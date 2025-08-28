import os, json




class Config:
    '''
    Loads a config from a JSON and sets attributes.
    '''
    def __init__(self, path_file:str = os.path.join(os.getcwd(), "config.json"), char_case:str = 'upper', char_sep:str = '_'):
        
        if char_case != 'upper' and char_case != 'lower':
            raise ValueError("char_case must be either 'upper' or 'lower' not: '{char_case}'.")

        with open(path_file, encoding="utf-8") as file:
            data = json.load(file) 

        config = _flatten_dict(data, char_sep=char_sep)

        if char_case == 'upper':
            for key, value in config.items():
                setattr(self, key.upper(), value)
        elif char_case == 'lower':
            for key, value in config.items():
                setattr(self, key.lower(), value)
            

def _flatten_dict(data:dict, key_parent:str = '', char_sep:str = '_') -> dict:
    '''
    Flattens dictionary.
        Args,
            :path_file:  filepath
            :key_parent: prefix (<key_parent>_...)
            :char_sep:   character seprating key layers
        Rets,
            :items:      dict
    '''
    items = {}
    for key, value in data.items():

        # Update key with parent key
        new_key = f'{key_parent}{char_sep}{key}' if key_parent else key

        # IF dict → Flatten embedded dictionary
        if isinstance(value, dict): 
            items.update(_flatten_dict(value, new_key, char_sep))
        
        # Else → Append 'key:value' pair to items
        else:                       
            items[new_key] = value
    
    return items
