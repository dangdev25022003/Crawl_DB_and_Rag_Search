import pandas as pd
import numpy as np
from typing import Optional
import logging

logger = logging.getLogger(__name__)


class DataCleaner:
    """Clean and preprocess Shopee product data from CSV"""
    
    def __init__(self, input_path: str, output_path: str):
        self.input_path = input_path
        self.output_path = output_path
    
    def clean(self) -> pd.DataFrame:
        """Main cleaning pipeline"""
        logger.info(f"Loading data from {self.input_path}")
        df = pd.read_csv(self.input_path)
        logger.info(f"Loaded {len(df)} rows")
        
        # Remove duplicates by itemid
        df = self._remove_duplicates(df)
        
        # Normalize numeric fields
        df = self._normalize_price(df)
        df = self._normalize_sold(df)
        df = self._normalize_rating(df)
        
        # Handle missing values
        df = self._handle_missing_values(df)
        
        # Save cleaned data
        df.to_csv(self.output_path, index=False)
        logger.info(f"Saved {len(df)} cleaned rows to {self.output_path}")
        
        return df
    
    def _remove_duplicates(self, df: pd.DataFrame) -> pd.DataFrame:
        """Remove duplicate products by itemid"""
        initial_count = len(df)
        df = df.drop_duplicates(subset=['itemid'], keep='first')
        removed = initial_count - len(df)
        logger.info(f"Removed {removed} duplicate products")
        return df
    
    def _normalize_price(self, df: pd.DataFrame) -> pd.DataFrame:
        """Normalize price field"""
        # Convert to numeric, handle errors
        df['price'] = pd.to_numeric(df['price'], errors='coerce')
        # Fill missing prices with median
        median_price = df['price'].median()
        df['price'] = df['price'].fillna(median_price)
        logger.info(f"Normalized price: median={median_price}")
        return df
    
    def _normalize_sold(self, df: pd.DataFrame) -> pd.DataFrame:
        """Normalize sold and historical_sold fields"""
        for col in ['sold', 'historical_sold']:
            if col in df.columns:
                df[col] = pd.to_numeric(df[col], errors='coerce').fillna(0)
                # Cap extreme values
                df[col] = df[col].clip(upper=df[col].quantile(0.99))
        logger.info("Normalized sold fields")
        return df
    
    def _normalize_rating(self, df: pd.DataFrame) -> pd.DataFrame:
        """Normalize rating_star_avg field"""
        if 'rating_star_avg' in df.columns:
            df['rating_star_avg'] = pd.to_numeric(df['rating_star_avg'], errors='coerce')
            # Fill missing with median rating
            median_rating = df['rating_star_avg'].median()
            df['rating_star_avg'] = df['rating_star_avg'].fillna(median_rating)
            # Clip to valid range [0, 5]
            df['rating_star_avg'] = df['rating_star_avg'].clip(0, 5)
            logger.info(f"Normalized rating: median={median_rating}")
        return df
    
    def _handle_missing_values(self, df: pd.DataFrame) -> pd.DataFrame:
        """Handle missing values in important fields"""
        # Fill missing categorical fields
        categorical_fields = ['name', 'image_url']
        for field in categorical_fields:
            if field in df.columns:
                df[field] = df[field].fillna('')
        
        # Fill missing numeric fields
        numeric_fields = ['cmt_count', 'liked_count', 'show_discount']
        for field in numeric_fields:
            if field in df.columns:
                df[field] = pd.to_numeric(df[field], errors='coerce').fillna(0)
        
        # Fill boolean fields
        boolean_fields = ['is_official_shop', 'is_mart', 'is_preferred_plus_seller']
        for field in boolean_fields:
            if field in df.columns:
                df[field] = df[field].fillna(False)
        
        logger.info("Handled missing values")
        return df


if __name__ == "__main__":
    # Example usage
    cleaner = DataCleaner(
        input_path="../Shopee_Crawler/data/pdp_detail.csv",
        output_path="../data/clean_products.csv"
    )
    cleaner.clean()
